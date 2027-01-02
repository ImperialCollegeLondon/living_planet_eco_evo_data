---
authors:
  - name: Jenna Lawson
  - name: David Orme
jupytext:
  formats: md:myst
  text_representation:
    extension: .md
    format_name: myst
    format_version: 0.13
    jupytext_version: 1.18.1
kernelspec:
  name: uvr-ecoevodata
  display_name: R (ecoevodata)
  language: R
short_title: Acoustic classifiers
---

# Species identification using acoustic classification

This practical uses acoustic classification models to identify bird species present in
the datasets from their calls. We will look at two models:

* The [Birdnet 3.0 model](https://birdnet-web.tucmi.de/)
* The [Google Perch v2
  model](https://research.google/pubs/perch-20-the-bittern-lesson-for-bioacoustics/)

:::{admonition} Setup check
Check the [setup instructions](../setup.md): have you installed the data and required
libraries for this practical.
:::

```{code-cell} r
:tags: [remove-output]
# Load packages
library(birdnetR)
library(stringr)
library(tidyr)
library(lubridate)
library(hms)
library(dplyr)
library(ggplot2)
library(vegan)
```

```{code-cell} r
:tags: [remove-cell]
# Added to force BirdnetR to use correct Python environment in Jupyter-Lab
Sys.setenv(RETICULATE_PYTHON = "managed")
reticulate::py_require("numpy<2.6")
```

:::{admonition} Field datasets
:class: important

The two small Monkswood and Parsonage Down datasets are used here to provide a quicker
demonstration of how to use these techniques. We have
[pre-processed](preprocessing/preprocessing.md) the much bulkier course data so that it
can be explored and used in coursework.

There are three datasets of acoustic classifier predictions in the `data/acoustics`
directory that have been created from the field recordings:

* `silwood_birdnet_v30_results.csv`
* `silwood_birdnet_v24_results.csv`
* `silwood_perch_v2_results.csv`

You can use these datasets in your coursework and we will look at them very briefly at
the end of the practical.
:::

## Check birdnetR version

The setup instructions install the `birdnetR` package using in development code from
GitHub and not the existing CRAN release (`0.3.2`). The package developers are in the
process of creating a new release that uses a changed API and provides access to the
newer Birdnet 3.0 model. This is fully functional but has not yet been officially
released on CRAN. This practical will not work if you install the older version - the
code snippet below must show `0.3.3.9000`.

```{code-cell} r
# Check the installed version
packageVersion("birdnetR")
```

## The Birdnet 3.0 model

The package requires the `birdnetR` package but this is a simple wrapper around the main
`birdnet` package, which is written in Python. When you first load a classification
model, the package should automatically setup the required Python environment. This can
take some time and you will see output about downloading Python packages and the model
data. Loading the model prints out some data about the model setup and the number of
acoustic classification classes (mostly bird calls, but some other sounds) included in
the model.

```{code-cell} r
# Load the default acoustic model (BirdNET V3.0). To get the older model, you can use:
#    birdnet_load(version = "2.4")
birdnet_model <- birdnet_load()
```

### Running the classifier

The function `birdnetR::birdnet_predict()` generates predictions of call data and
species identifications from set of audio files. Running the prediction will take a few
minutes and prints out a processing report at the end.

```{code-cell} r
# First compile file lists
monkswood_files <- list.files(
  "../data/acoustics/Monkswood_dawn",
  pattern = "\\.wav$",
  full.names = TRUE
)

# Run BirdNET predictions for Monkswood
monkswood_birdnet <- birdnet_predict(
  birdnet_model,
  monkswood_files,
  min_confidence = 0.1,
  top_k = 5
)
```

One thing to be careful of here - the returned object `monkswood_birdnet` is not R data.
It links to a Python object run by `birdnetR` and if we want to use the data in R, then
we have to explicitly convert it to a data frame.

```{code-cell} r
# Convert predictions into a dataframe
monkswood_birdnet <- as.data.frame(monkswood_birdnet)
```

We can then repeat classification using the files for the Parsonage Down site:

```{code-cell} r
# First compile file lists
parsonage_files <- list.files(
  "../data/acoustics/Parsonage_dawn",
  pattern = "\\.wav$",
  full.names = TRUE
)

# Run BirdNET predictions
parsonage_birdnet <- birdnet_predict(
  birdnet_model,
  parsonage_files,
  min_confidence = 0.1,
  top_k = 5
)

parsonage_birdnet <- as.data.frame(parsonage_birdnet)
```

### Prediction details

When you run any acoustic classifier on a recording, it splits the sound up into shorter
samples (usually ~3-5 seconds, depending on the model) and then matches that sample
against *all* of the acoustic classes in the model. The model generates a confidence
value for each class against each sample. You can ask the model to give you the
confidence for all classes, but that is a *lot* of data: 11725 classes x 20 samples =
234500 rows for a 1 minute file and 3s samples with the Birdnet 3.0 model, most of which
are noise.

The prediction methods have two ways to reduce the data output to more useful
information - we've just explicitly set these values to the defaults above (see
`?birdnet_predict.birdnet_model_acoustic()` for details).

* `min_confidence` filters the returned results by the minimum confidence value.
* `top_k` acts as a further filter by only returning the `k` records with the highest
  confidence for each sample.

### Compiling the dataset

We can now combine the two sets of predictions into a single dataframe and add some
additional data.

The time data here is tricky as we need to extract the time components from the file
name. The code here uses regular expressions to extract the data. You can look at a
[detailed breakdown](https://regex101.com/r/gYuXBU/3) of the regular expression, but the
basic explanation is that the code takes a filename like `20240802_054502.WAV` and looks
for a pattern at the start of the string that consists of 8 digits, an underscore and
then 6 digits.

There are certainly easier ways of getting at this data, but once you start working in
data science, it is *really* worth understanding the power of regular expressions and
their ability to parse structured text for you.

Since we will be doing this several times, we will write this code as a short function
that we can use so that we [don't repeat
ourselves](https://en.wikipedia.org/wiki/Don%27t_repeat_yourself).

```{code-cell} r
site_merger <- function(site1, site2) {
  #' Function to combine two sites and add file and datetime fields

  predictions <- rbind(site1, site2)

  # Add the filename and drop the long path name, since the sites are labelled
  predictions$file <- basename(predictions$input)
  predictions$input <- NULL

  # Extract recording date using a regular expression and convert to a datetime format
  predictions$datetime <- as.POSIXct(
    str_extract(predictions$file, "^[0-9]{8}_[0-9]{6}"),
    format = "%Y%m%d_%H%M%S"
  )

  # Get the time of day of the call
  predictions$time <- as_hms(predictions$datetime)

  # Return the result
  return(predictions)
}
```

We can now use the function to combine the data:

```{code-cell} r
# Label the sites and then combine the predictions and add file and time stamps
monkswood_birdnet$site <- "MW"
parsonage_birdnet$site <- "PD"
predictions_birdnet <- site_merger(monkswood_birdnet, parsonage_birdnet)

head(predictions_birdnet)
```

We can now save the data within the practical folder:

```{code-cell} r
:tags: [remove-output]
output_folder <- "outputs"
dir.create(output_folder)
write.csv(
  predictions_birdnet,
  file.path(output_folder, "predictions_birdnet.csv"),
  row.names = FALSE,
  quote = FALSE
)
```

### Adding geographic confidence

If you look at the species predictions from that model, you will see that some of the
species do not seem plausible for the UK. Run the command below and browse through the
results: the [Taiwan Barbet (*Psilopogon
nuchalis*)](https://en.wikipedia.org/wiki/Taiwan_barbet) seems like a bold claim for the
UK.

```{code-block} r
table(predictions_birdnet$species_name)
```

The model prediction method matches sound samples against *all* known species classes in
the model and returns all classifications that sound similar, even if they are
geographically extremely unlikely. The BirdNET framework includes a geographic model:

```{code-cell} r
# Load the BirdNET geographic model
geo_model <- birdnet_load(type = "geo")
```

The model can be used to give *geographic* confidence values for each of its classes
(again, mostly bird species but with some other sound classes) given a location and a
time. See the help for details at `?birdnet_predict.birdnet_model_geo()` but:

* remember to be realistic about [GPS precision](https://xkcd.com/2170/), and
* the model uses a 48 week year!

```{code-cell} r
monkswood_geo <- birdnet_predict(
  geo_model,
  latitude = 52.41,
  longitude = -0.24,
  week = 32,
  min_confidence = 0
)

# Convert to a data frame and rename confidence to avoid
# confusion with acoustic confidence
monkswood_geo <- as.data.frame(monkswood_geo) |>
  rename(geo_confidence = confidence)
```

Note that we have deliberately set the minimum *geographic* confidence to zero - this
returns the predicted confidence for all species, so that we can add geographic
confidence alongside the existing *acoustic* confidences. We can merge on species name
to add the geographic confidence for each species for this site to the data frame.

```{code-cell} r
monkswood_birdnet <- merge(
  monkswood_birdnet,
  monkswood_geo,
  by = "species_name"
)
```

We can repeat the process for Parsonage Down, recorded in the same week:

```{code-cell} r
parsonage_geo <- birdnet_predict(
  geo_model,
  latitude = 51.17,
  longitude = -1.93,
  week = 32,
  min_confidence = 0
)
parsonage_geo <- as.data.frame(parsonage_geo) |>
  rename(geo_confidence = confidence)
parsonage_birdnet <- merge(
  parsonage_birdnet,
  parsonage_geo,
  by = "species_name"
)
```

We can now re-combine the datasets and add extra information as before, and then
overwrite the existing CSV with a new one that adds the geographic confidence:

```{code-cell} r
predictions_birdnet <- site_merger(monkswood_birdnet, parsonage_birdnet)

# Save the dataset
write.csv(
  predictions_birdnet,
  file.path(output_folder, "predictions_birdnet.csv"),
  row.names = FALSE,
  quote = FALSE
)
```

### Direct geographic filtering

The approach above allows use to explore the two confidence values and apply different
thresholds. However, you can pass a list of species names directly to the acoustic
classifier to restrict predictions to a particular set. This is commonly used to apply a
geographic filter to the results from the classifier. This can be very useful in
reducing the size of prediction result sets but it is *functionally identical* to
applying a geographic filter after acoustic classification. The code below gives an
example of using this approach:

```{code-block} r
# Apply a geographic model with a geographic threshold
alternative_geo <- birdnet_predict(
  geo_model,
  latitude = 51.17,
  longitude = -1.93,
  week = 32,
  min_confidence = 0.3
)
alternative_geo <- as.data.frame(alternative_geo)

# The geo model includes a few things that aren't in the acoustic model and which need
# to be removed from the list first
birdnet_acoustic_species <- birdnet_list_species(birdnet_model)
alternative_geo <- alternative_geo[
  alternative_geo$species_name %in% birdnet_acoustic_species,
]

# Pass the list of species to the classifier as well as applying any filtering
# on the acoustic confidences
alternative_birdnet <- birdnet_predict(
  model = birdnet_model,
  files = parsonage_files,
  species_list = alternative_geo$species_name,
  min_confidence = 0.1,
  top_k = 5
)
```

## The Perch V2 model

The `birdnetR` package also provides the alternative Perch v2 classifier developed by
Google.

```{code-cell} r
reticulate::py_config()
reticulate::py_require()
reticulate::import("numpy")$`__version__`
```

```{code-cell} r
reticulate::py_last_error()
```

```{code-cell} r
# Load Google's Perch v2 model
perch_model <- birdnet_load_perch()
```

```{code-cell} r
reticulate::py_config()
reticulate::py_require()
reticulate::import("numpy")$`__version__`
```

### Confidence values in the Perch model

The confidence values returned by the Perch model are not calculated in the same way as
BirdNET. The model can return various options, shown below, but none of these are
directly comparable to BirdNET confidences, so comparing predictions can require
calibration, which we do not cover here. The options are:

* By default, Perch returns [logit](https://en.wikipedia.org/wiki/Logit) confidence
  values.
* The `apply_sigmoid=TRUE` converts these values using the inverse logit function.
  Although this then uses the same $(0,1)$ scale as BirdNET confidences, the different
  modelling approach means that it is extremely common to have a large number of
  confidence values close to 1 on this scale.
* The `apply_softmax=TRUE` option returns values that express relative confidence across
  *all* model classes in the classifier by using the [softmax
  function](https://en.wikipedia.org/wiki/Softmax_function). These tend to give lower
  confidences on average than BirdNET but make it easier to see the differences in
  confidence for different species.

The table below shows the different scores for the top 10 species for one single sample.
The calculations here show an important point - the model *calculates an acoustic
confidence score for every single class in the model*. Normally you only see those with
a confidence above `min_confidence`, and if that gives many options, you only see the
first `top_k`, but the example below is set up to calculate across all classes.

You do not need to work through the code for this, but it is here if you want to look!

```{code-cell} r
:tags: [hide-input]
# Run the standard perch model with logit scores on a single file, setting the
# minimum_confidence and top_k parameters so that a value is predicted for every
# single class in the model. Use reticulate::py_capture_output() to hide the reporting
# output from the model
stdout <- reticulate::py_capture_output(
  raw <- birdnet_predict(
    model = perch_model,
    files = parsonage_files[1],
    apply_sigmoid = FALSE, # Raw logit confidences
    min_confidence = -Inf, # No confidence filtering at all
    top_k = NULL # Return all values not just the top K
  )
)

# Rename confidence, drop down to the first sample (0 - 5 seconds) from the file
# and sort by logit confidence
scores <- as.data.frame(raw) |>
  rename(logit = confidence) |>
  filter(start_time == 0) |>
  arrange(desc(logit))

# Calculate the alternative confidence scores - without rerunning the model
scores$sigmoid <- exp(scores$logit) / (1 + exp(scores$logit))
scores$softmax <- exp(scores$logit) / sum(exp(scores$logit))

# Show the top 10
head(subset(scores, select = c(species_name, logit, sigmoid, softmax)), n = 10)
```

We will use the `softmax` scores in the models below and a minimum confidence of 0.01.
This is likely to return more species than Birdnet, but using the same value of 0.1
would return fewer - this is where calibration is needed!

### Running the classifier

The code to fit the models is very similar to the BirdNet model: it just needs the
different classifier model and the changed settings to return softmax confidence values.

```{code-cell} r
# Run Perch predictions
monkswood_perch <- birdnet_predict(
  model = perch_model,
  files = monkswood_files,
  apply_softmax = TRUE,
  min_confidence = 0.01
)
monkswood_perch <- as.data.frame(monkswood_perch)

parsonage_perch <- birdnet_predict(
  model = perch_model,
  files = parsonage_files,
  apply_softmax = TRUE,
  min_confidence = 0.01
)
parsonage_perch <- as.data.frame(parsonage_perch)
```

We can label and combine the predictions as before:

```{code-cell} r
monkswood_perch$site <- "MW"
parsonage_perch$site <- "PD"
predictions_perch <- site_merger(monkswood_perch, parsonage_perch)

write.csv(
  predictions_perch,
  file.path(output_folder, "predictions_perch.csv"),
  row.names = FALSE,
  quote = FALSE
)
```

### Adding geographic confidence

The Perch v2 model does not come with its own geographic model, but we can use the
Birdnet v3.0 geographic model to apply a geographic filter to the Perch predictions.
There are two problems:

* The Perch model uses pure scientific names as labels, where Birdnet uses a combination
  of scientific name and common name. This is easy to fix.
* The two models do not use the exact same taxonomy - so not all names will match as
  expected. This is *absolutely not* easy to fix, so we are not going to try.

We are again using a regular expression to get the species names: find a group of at
least one character that are *not* an underscore (`[^_]+`), anchored at the start of the
string and followed by an underscore (see also [a detailed
explanation](https://regex101.com/r/LZtDhx/1)).

```{code-cell} r
# Extract scientific names from Birdnet labels
monkswood_geo$sci_name <- str_extract(
  monkswood_geo$species_name,
  "^([^_]+)_",
  group = 1
)
parsonage_geo$sci_name <- str_extract(
  parsonage_geo$species_name,
  "^([^_]+)_",
  group = 1
)
```

We can now add the geographic confidence from the BirdNET geo model onto the species
predictions from the Perch model. We need to tell `merge()` which two columns match
because they have different names and setting `all.x=TRUE` makes sure that all
predictions are kept even when the geographic model does not have a matching confidence.

```{code-cell} r
# Add the geo_confidence to species predictions
monkswood_perch <- merge(
  monkswood_perch,
  subset(monkswood_geo, select = c(sci_name, geo_confidence)),
  by.x = "species_name",
  by.y = "sci_name",
  all.x = TRUE
)

parsonage_perch <- merge(
  parsonage_perch,
  subset(parsonage_geo, select = c(sci_name, geo_confidence)),
  by.x = "species_name",
  by.y = "sci_name",
  all.x = TRUE
)
```

We can pull out predictions with NA geographic confidence values to see any mismatches
between the classes from two models.

```{code-cell} r
unique(monkswood_perch$species_name[which(is.na(
  monkswood_perch$geo_confidence
))])
```

```{code-cell} r
unique(parsonage_perch$species_name[which(is.na(
  parsonage_perch$geo_confidence
))])
```

There are some pretty odd sound classes in Perch! The model also includes non-avian
species (frogs and crickets), but there are some bird species missing geographic
confidence that are likely due to taxonomic changes. For example:

* The Hairy Woodpecker (*Dryobates villosus*) is labelled as *Leuconotopicus villosus*
  in the [Birdnet
  model](https://birdnet.cornell.edu/taxonomy/species/Leuconotopicus%20villosus).
* The Mangrove warbler (*Setophaga petechia*) is likely split from the American yellow
  warbler (*Setophaga aestiva*).

```{code-cell} r
predictions_perch <- site_merger(monkswood_perch, parsonage_perch)
head(predictions_perch)
```

And again, update the predictions file to add the geographic confidence values.

```{code-cell} r
write.csv(
  predictions_perch,
  file.path(output_folder, "predictions_perch.csv"),
  row.names = FALSE,
  quote = FALSE
)
```

## Exploring the predictions

We will first combine the predictions from the two models, labelling the rows by model
and also adding a shared field containing the scientific names.

```{code-cell} r
# Label model
predictions_birdnet$model <- "BN_3"
predictions_perch$model <- "P_2"

# Add scientific name field
predictions_perch$sci_name <- predictions_perch$species_name
predictions_birdnet$sci_name <- str_extract(
  predictions_birdnet$species_name,
  "^([^_]+)_",
  group = 1
)

# Combine predictions
predictions <- rbind(predictions_birdnet, predictions_perch)
```

### Patterns of acoustic and geographic confidence

We can look at the relationship between acoustic and geographic confidence:

```{code-cell} r
ggplot(predictions, aes(confidence, geo_confidence)) +
  geom_point() +
  facet_wrap(~model) +
  theme_bw()
```

Remember that the geographic confidence will be the same for every prediction of a given
species, but the acoustic confidence will vary between each acoustic sample. We can look
at how the number of species included in the predictions decreases as we apply a
geographic confidence threshold.

First, we drop down to unique combinations of model, site, species and geographic
confidence:

```{code-cell} r
species_data <- unique(
  subset(
    predictions,
    select = c("model", "site", "sci_name", "geo_confidence")
  )
)

species_counts <- xtabs(~ model + site, data = species_data)
species_counts
```

Those counts include *all* species - we have filtered the predictions by acoustic
confidence but not yet by geographic confidence. We can loop over a range of geographic
confidence threshold values and plot how species richness changes with that threshold.

```{code-cell} r
# Define a set of threshold values
geo_thresholds <- seq(0, 0.99, by = 0.01)

# Create a 2 x 2 x N array to hold tables like species_counts for each threshold
# and label the dimensions
counts <- array(dim = c(2, 2, length(geo_thresholds)))
dimnames(counts) <- c(
  dimnames(species_counts),
  list(geo_confidence = geo_thresholds)
)

# Loop over the values, filling in the array
for (idx in seq_along(geo_thresholds)) {
  counts[,, idx] <- xtabs(
    ~ model + site,
    subset(species_data, geo_confidence >= geo_thresholds[idx])
  )
}
```

We can now plot how the species counts for each site and model change with the
threshold.

```{code-cell} r
# Plot the count of species with geo threshold for the two sites and models
plot(
  counts["BN_3", "PD", ] ~ geo_thresholds,
  type = 'l',
  col = "blue",
  ylim = range(counts)
)
lines(counts["BN_3", "MW", ] ~ geo_thresholds, col = "red")
lines(counts["P_2", "PD", ] ~ geo_thresholds, col = "blue", lty = 2)
lines(counts["P_2", "MW", ] ~ geo_thresholds, col = "red", lty = 2)
legend(
  'topright',
  lty = c(1, 1, 2, 2),
  col = c('blue', 'red', 'blue', 'red'),
  legend = c("PD - Birdnet", "MW - Birdnet", "PD - Perch", "MW - Perch"),
  bty = "n"
)
```

The curves show that about half the species are geographically pretty unlikely, but
after that drop off the curves are fairly flat so some low intermediate confidence
threshold seems reasonable.

```{code-cell} r
predictions <- subset(predictions, geo_confidence > 0.3)
```

### Community matrices

We can now create community matrices for the data. These are two dimensional matrices
with species as columns and sites as rows, so we first combine the site and model labels
so we can tabulate counts in 2 dimensions. We can then use `xtabs` to generate a
contingency table of prediction counts by site and species:

```{code-cell} r
predictions$model_site <- paste(predictions$model, predictions$site, sep = '_')
detections <- xtabs(~ model_site + sci_name, data = predictions)
```

That does not print out conveniently, so we can convert it to a dataframe with rows as
species and sort it by decreasing total number of detections:

```{code-cell} r
species_data_frame <- as.data.frame.matrix(t(detections)) %>%
  arrange(desc(rowSums(.)))
head(species_data_frame, n = 10)
```

There are clear differences between the sites just from the top 10 species - and the
number of detections is highly variable. In fact, most species are only detected a
handful of times:

```{code-cell} r
hist(
  detections[detections > 0],
  main = "Species detections at a site when present",
  xlab = "Number of detections"
)
```

### Species overlap between sites

We can convert the detection counts to a presence absence matrix for the sites and
species. We can then use [matrix
multiplication](https://en.wikipedia.org/wiki/Matrix_multiplication) to get counts of
shared and unique species for pairs of plots. This counts up the species that co-occur
is pairwise combinations of site rows. Note that this is symmetrical and the diagonal is
the site species richness (the number of species shared with itself).

```{code-cell} r
# Create a presence absence matrix
presence_absence <- detections > 0
# Get shared species between pairs of sites/models
presence_absence %*% t(presence_absence)
```

If we repeat that but replace one side of the multiplication with the negation of the
matrix (swapping `TRUE` and `FALSE` values) then instead we count species that are
present in one site but not in the other. This is *not* symmetrical and the diagonal is
always zero - there are no species differences between a site and itself.

```{code-cell} r
presence_absence %*% t(!presence_absence)
```

### Species diversity indices

We can use the community matrix to calculate classic species diversity indices like the
Shannon index using the `vegan` package between sites. Note that here we are making
quite a few assumptions:

1. that call count is a reasonable proxy for the relative abundance of species at the
   sites, and
2. that sampling effort (both length of sampling and effective sampled area) is equal
   between the two sites, and
3. that the two models are equally good!

```{code-cell} r
# Calculate diversity and species number in each site from the community matrix
site_diversity <- data.frame(
  site = rownames(detections),
  n_species = specnumber(detections),
  shannon_diversity = diversity(detections)
)

site_diversity
```

A better approach to estimating diversity is to use Hill numbers to calculate effective
number of species.

```{code-cell} r
hill_scores <- renyi(detections, hill = TRUE)

hill_scores
```

Hill numbers ($^{a}H$) are calculated with a range of scaling parameters ($a$): when
$a=0$ the value is the total number of species and increasing $a$ decreases the
influence of rarer species on effective number of species. Comparing sites using curves
calculated with a range of $a$ values shows which sites are consistently more or less
diverse, regardless of species relative abundance.

```{code-cell} r
plot(hill_scores)
```

## Silwood data

This section introduces the prediction data that has been pre-processed from the
recorders that you deployed. We have provided files containing predictions from each of
the two models across all of recordings.

```{code-cell} r
# Load the predictions
silwood_birdnet_30 <- read.csv(
  '../data/acoustics/silwood_birdnet_v30_results.csv'
)

# This is a _lot_ of data!
str(silwood_birdnet_30)
```

We can look at the total species count across sites and the most common species:

```{code-cell} r
# Get a table of species counts
species_counts <- data.frame(xtabs(~species_name, silwood_birdnet_30)) |>
  arrange(desc(Freq))
# How many species?
nrow(species_counts)
```

```{code-cell} r
head(species_counts, n = 20)
```

Many of those commonly detected species are *definitely* not in Silwood, so we should
apply geographic filtering to remove unlikely species, using a threshold:

```{code-cell} r
silwood_geo <- birdnet_predict(
  geo_model,
  latitude = 51.41,
  longitude = -0.65,
  week = 37, # Start of October
  min_confidence = 0.3
)
silwood_geo <- as.data.frame(silwood_geo) |>
  arrange(desc(confidence))

head(silwood_geo)
```

Now, there is a problem here that we ignored earlier. You would *hope* that the matching
version 3.0 of the acoustic and geographic models use the same labels: they do *mostly*
but there are some differences. Rather than just trusting the labels and dropping rows,
we will double check what is being discarded:

```{code-cell} r
# Mark species in the detections that are included in the geo model
silwood_birdnet_30$local <- silwood_birdnet_30$species_name %in%
  silwood_geo$species_name

# Count detections that will be dropped by the geographic filter
dropped_counts <- data.frame(xtabs(
  ~species_name,
  silwood_birdnet_30,
  subset = !local
)) |>
  arrange(desc(Freq))

# Look at the most common drops
head(dropped_counts, n = 20)
```

Those all look sensible *except* for the Eurasian Wren, which very definitely occurs in
Silwood. We can look for the common name in the geographic model labels:

```{code-cell} r
# Label for the Eurasian Wren in the geo model
silwood_geo[grepl("Eurasian Wren", silwood_geo$species_name), ]
```

This is one of the rare mismatch cases: the acoustic model uses the binomial *Nannus
troglodytes* while the geographic model uses *Troglodytes troglodytes*. We need to add
this label to the list of valid local labels to make sure we keep those records.

```{code-cell} r
# Just get a list of species names and add the wren label
silwood_geo <- c(silwood_geo$species_name, "Nannus troglodytes_Eurasian Wren")
```

We can now filter and not lose the wren detections.

```{code-cell} r
silwood_birdnet_30 <- subset(
  silwood_birdnet_30,
  species_name %in% silwood_geo
)
```

If we recalculate the species detection counts, we get a much more plausible number of
species and detection table.

```{code-cell} r
# Get a table of species counts
species_counts <- data.frame(xtabs(~species_name, silwood_birdnet_30)) |>
  arrange(desc(Freq))
# How many species?
nrow(species_counts)
```

```{code-cell} r
# Top 20 most frequent detections, _including_ the Wren!
head(species_counts, n = 20)
```

We can also calculate a community matrix for sites, as above:

```{code-cell} r
silwood_birdnet_community <- xtabs(
  ~ site + species_name,
  data = silwood_birdnet_30
)

head(t(silwood_birdnet_community))
```

To show something new with this data, because these recordings run through the whole
daily cycle, we can look at daily activity patterns. First we need to extract timestamps
from the filenames and get the hour of each prediction:

```{code-cell} r
# Extract the time from the file name and convert to datetime
silwood_birdnet_30$file_timestamp <- as.POSIXct(
  str_extract(
    string = silwood_birdnet_30$input,
    pattern = "([0-9]{8}_[0-9]{6}).wav$",
    group = 1
  ),
  format = "%Y%m%d_%H%M%S"
)
# Get the time when the prediction sample starts
silwood_birdnet_30$call_timestamp <- silwood_birdnet_30$file_timestamp +
  silwood_birdnet_30$start_time
# Extract the hour of the day from the timestamp
silwood_birdnet_30$hour <- hour(silwood_birdnet_30$call_timestamp)
# Convert the species name to a factor
silwood_birdnet_30$species_name <- as.factor(silwood_birdnet_30$species_name)
```

We can now use `geom_bar()` to aggregate detections by hour across the predictions to
generate per site plots of calling time for a species:

```{code-cell} r
ggplot(
  data = subset(silwood_birdnet_30, species_name == "Strix aluco_Tawny Owl"),
  mapping = aes(x = hour)
) +
  geom_bar() +
  facet_wrap(~site) +
  labs(title = "Strix aluco") +
  theme_bw()
```
