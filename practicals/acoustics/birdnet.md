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
short_title: BirdNET
---

# Species identification using BirdNET and Perch

This practical uses acoustic classification models to identify bird species present in
the datasets from their calls. We will look at two models:

* The [Birdnet 3.0 model](https://birdnet-web.tucmi.de/)
* The [Google Perch v2 model](https://research.google/pubs/perch-20-the-bittern-lesson-for-bioacoustics/)

:::{admonition} Setup check

Check the [setup instructions](../setup.md): have you installed the data and required
libraries for this practical.

:::

```{code-cell} R
:tags: ['remove-output']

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

:::{admonition} Field datasets
:class: important

The two small Monkswood and Parsonage Down datasets are used here to provide a quicker
demonstration of how to use these techniques. We have
[pre-processed](preprocessing/preprocessing.md) the much bulkier course data so that it
can be explored and used in coursework.
:::

## Check birdnetR version

The setup instructions install the `birdnetR` package using in development code from
GitHub and not the existing CRAN release (`0.3.2`). The package developers are in the
process of creating a new release that uses a changed API and provides access to
the newer Birdnet 3.0 model. This is fully functional but has not yet been officially
released on CRAN. This practical will not work if you install the older version - the
code snippet below must show `0.3.3.9000`.

```{code-cell} R
# Check the installed version
packageVersion("birdnetR")
```

## The Birdnet 3.0 model

The package requires the `birdnetR` package but this is a simple wrapper around the main
`birdnet` package, which is written in Python. When you first load a classification
model, the package should automatically setup the required Python environment. This can
take some time and you will see output about downloading Python packages and the model
data.

```{code-cell} R
# Load the default acoustic model (BirdNET V3.0). To get the older model, you can use:
#    birdnet_load(version = "2.4")
birdnet_model <- birdnet_load()
```

### Running the classifier

The function `birdnetR::birdnet_predict()` generates predictions of call data and
species identifications from set of audio files. Running the prediction will take a few
minutes and prints out a processing report at the end.

```{code-cell} R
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
  min_confidence = 0.1
)
```

One thing to be careful of here - the returned object `monkswood_birdnet` is not R
data. It links to a Python object run by `birdnetR` and if we want to use the data -
rather than just saving it - we have to explicitly convert it to a data frame.

```{code-cell} R
# Convert predictions into a dataframe
monkswood_birdnet <- as.data.frame(monkswood_birdnet)
```

We can then repeat classification using the files for the Parsonage Down site:

```{code-cell} R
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
  min_confidence = 0.1
)

parsonage_birdnet <- as.data.frame(parsonage_birdnet)
```

#### Compiling the dataset

We can now combine the two sets of predictions into a single dataframe and add some
additional data to the data frames.

The time data here is tricky as we need to extract the time components from the file
name. The code here uses regular expressions to extract the data. You can look at a
[detailed breakdown](https://regex101.com/r/gYuXBU/3) of the regular expression, but the
basic explanation is that the code takes a filename like `20240802_054502.WAV` and looks
for a pattern at the start of the string that consists of 8 digits, an underscore and
then 6 digits.

There are certainly easier ways of getting at this data, but once you start working in
data science, it is _really_ worth understanding the power of regular expressions and
their ability to parse structured text for you.

Since we will be doing this several times, we will write this code as a short function
that we can use so that we [don't repeat
ourselves](https://en.wikipedia.org/wiki/Don%27t_repeat_yourself).

```{code-cell} R
site_merger <- function(site1, site2){
  #' Function to combine two sites and add file and datetime fields

  predictions <- rbind(site1, site2)

  # Add the filename and drop the long path name, since the sites are labelled
  predictions$file <- basename(predictions$input)
  predictions$input <- NULL

  # Extract recording date using a regular expression and convert to a datetime format
  predictions$datetime <- as.POSIXct(
    str_extract(predictions$file, "^[0-9]{8}_[0-9]{6}"),
    format="%Y%m%d_%H%M%S"
  )

  # Get the time of day of the call
  predictions$time <- as_hms(predictions$datetime)

  # Return the result
  return(predictions)
}
```

We can now use the function to combine the data:

```{code-cell} R
# Label the sites and then combine the predictions and add file and time stamps
monkswood_birdnet$site <- "Monkswood"
parsonage_birdnet$site <- "Parsonage Down"
predictions_birdnet <- site_merger(monkswood_birdnet, parsonage_birdnet)

head(predictions_birdnet)
```

We can now save the data within the practical folder:

```{code-cell} R
output_folder <- "outputs"
dir.create(output_folder)
write.csv(
  predictions_birdnet,
  file.path(output_folder, "predictions_birdnet.csv"),
  row.names=FALSE,
  quote=FALSE
)
```

### Applying geographic restrictions

If you look at the species predictions from that model, you will see that some of the
species do not seem plausible for the UK. Run the command below and browse through the
results: the [Taiwan Barbet (_Psilopogon
nuchalis_)](https://en.wikipedia.org/wiki/Taiwan_barbet) seems like a bold claim for the
UK.

```{code-block} R
table(predictions_birdnet$species_name)
```

The model prediction method matches sound samples against _all_ known species classes in
the model and returns all classifications that sound similar, even if they are
geographically extremely unlikely. The BirdNET framework includes a geographic model:

```{code-cell} R
# Load the BirdNET geographic model
geo_model <- birdnet_load(type = "geo")
# Look at the model description
print(geo_model)
```

The model can be used to give _geographic_ confidence values for each of its classes
(mostly bird species) given a location and a time. See the help for details at
`?birdnet_predict.birdnet_model_geo()` but:

* remember to be realistic about [GPS precision](https://xkcd.com/2170/), and
* the model uses a 48 week year!

```{code-cell} R
monkswood_geo <- birdnet_predict(
  geo_model,
  latitude = 52.41,
  longitude = -0.24,
  week = 32,
  min_confidence = 0
)

# Convert to a data frame and rename confidence to avoid
# confusion with acoustic confidence
monkswood_geo <- as.data.frame(monkswood_geo) |> rename(geo_confidence = confidence)
```

Note that we have deliberately set the minimum _geographic_ confidence to zero - this
returns the predicted confidence for all species, so that we can add geographic
confidence alongside the existing _acoustic_ confidences. We can merge on species name
to add the geographic confidence for each species for this site to the data frame.

```{code-cell} R
monkswood_birdnet <- merge(monkswood_birdnet, monkswood_geo, by="species_name")
```

We can repeat the process for Parsonage Down, recorded in the same week:

```{code-cell} R
parsonage_geo <- birdnet_predict(
  geo_model,
  latitude = 51.17,
  longitude = -1.93,
  week = 32,
  min_confidence = 0
)
parsonage_geo <- as.data.frame(parsonage_geo) |> rename(geo_confidence = confidence)
parsonage_birdnet <- merge(parsonage_birdnet, parsonage_geo, by="species_name")
```

We can now re-combine the datasets and add extra information as before:

```{code-cell} R
predictions_birdnet <- site_merger(monkswood_birdnet, parsonage_birdnet)

# Save the dataset
write.csv(
  predictions_birdnet_geo,
  file.path(output_folder, "predictions_birdnet_geo.csv"),
  row.names=FALSE,
  quote=FALSE
)
```

We can look at the resulting acoustic and geographic confidences:

```{code-cell} R
par(mar=c(3,3,1,1), mgp=c(2,1,0))
plot(
  geo_confidence ~ confidence,
  data = predictions_birdnet,
  xlab="Acoustic confidence",
  ylab="Geographic confidence"
)
```

We can then filter using the geographic confidence to compare species communities
between the two sites:

```{code-cell} R
xtabs(~ species_name + site, data=predictions_birdnet, subset=geo_confidence > 0.6)
```

### Using a species list with the acoustic classifier

There is an alternative approach to this approach. You can specify a particular
geographic confidence in the geographic model and then pass the resulting list of
species names to the acoustic model and only species in the named list will be returned.

This can be very useful in reducing the size of prediction result sets but it is
_functionally identical_ to applying a geographic filter after acoustic classification.
The code below gives an example of using this approach:

```{code-block} R
alternative_geo <- birdnet_predict(
  geo_model,
  latitude = 51.17,
  longitude = -1.93,
  week = 32,
  min_confidence = 0.3
)

alternative_geo <- alternative_geo[
  alternative_geo$species_name %in% birdnet_acoustic_species,
]

alternative_birdnet <- birdnet_predict(
  model=birdnet_model,
  files= parsonage_files,
  species_list = alternative_geo$species_name,
  min_confidence = acoustic_threshold
)
```

## The Perch V2 model

The `birdnetR` package also provides the alternative Perch v2 classifier developed by
Google. The classifier does not work in exactly the same way, so it is hard to make
direct comparisons.

```{code-cell} R
# Load Google's Perch v2 model
perch_model <- birdnet_load_perch()
```

### Confidence values in the Perch model

The confidence values returned by the Perch model are calculated in the same way as
BirdNET. The model can return various options, shown below, but none of these are
directly comparable to BirdNET confidences. The options are:

* By default, Perch returns [logit](https://en.wikipedia.org/wiki/Logit) confidence
  values.
* The `use_sigmoid=TRUE` returns values in $(0,1)$, converted using the inverse logit
  function. Although these use the same scale as BirdNET confidences, the different
  modelling approach means that it is extremely common to have a large number of
  confidence values close to 1 on this scale.
* The `use_softmax=TRUE` option returns values that express confidence as relative
  values across _all_ model classes by using the
  [softmax function](https://en.wikipedia.org/wiki/Softmax_function). These tend to give
  lower confidences than BirdNET but make it easier to see the differences in confidence
  for different species.

The table below shows the different scores for the top 10 species for one single
sample. This also shows an important point - the model _will give you a confidence score
for every class in the model_. Normally you only see those with a confidence above
`min_confidence`, and if that gives many options, you only see the first `top_k`, but
the example below is set up to calculate across all classes.

You do not need to work through the code for this, but it is here if you want to
look!

```{code-cell} R
:tags: [hide-input]

# Run the standard perch model with logit scores on a single file, setting the
# minimum_confidence and top_k parameters so that a value is predicted for every
# single class in the model. Use reticulate::py_capture_output() to hide the reporting
# output from the model
stdout <- reticulate::py_capture_output(raw <- birdnet_predict(
  model = perch_model,
  files = parsonage_files[1],
  apply_sigmoid = FALSE,
  min_confidence = -Inf,
  top_k=NULL,
  progress="minimal"
))

# Drop down to the first sample (0 - 5 seconds) and rename confidence
scores <- as.data.frame(raw) |>
    rename(logit=confidence)|>
    filter(start_time==0) |>
    arrange(desc(logit))

# Calculate the alternative confidence scores - without rerunning the model
scores$sigmoid <-  exp(scores$logit) / (1 + exp(scores$logit))
scores$softmax <- exp(scores$logit)/sum(exp(scores$logit))

head(subset(scores, select=c(species_name, logit, sigmoid, softmax)), n=10)
```

We will use the `softmax` scores in the models below.

### Fitting the acoustic classifier

The code to fit the models is very similar to the BirdNet model: it just needs the
different classifier model and the changed settings to return softmax confidence values.

```{code-cell} R
# Run Perch predictions
monkswood_perch <- birdnet_predict(
  model = perch_model,
  files = monkswood_files,
  apply_softmax = TRUE,
  min_confidence = 0.1
)
monkswood_perch <- as.data.frame(monkswood_perch)

parsonage_perch <- birdnet_predict(
  model = perch_model,
  files = parsonage_files,
  apply_softmax = TRUE,
  min_confidence = 0.1
)
parsonage_perch <- as.data.frame(parsonage_perch)
```

We can label and combine the predictions as before:

```{code-cell} R
monkswood_perch$site <- "Monkswood"
parsonage_perch$site <- "Parsonage Down"
predictions_perch <- site_merger(monkswood_perch, parsonage_perch)

write.csv(
  predictions_perch,
  file.path(output_folder, "predictions_perch.csv"),
  row.names=FALSE,
  quote=FALSE
)
```

### Applying geographic filtering

The Perch v2 model does not come with its own geographic model, but we can use the
Birdnet v3.0 geographic model to apply a geographic filter to the Perch predictions.
There are two problems:

* The Perch model use pure scientific names as labels, where Birdnet uses a combination
  of scientific name and common name. This is easy to fix.
* The two models do not use the exact same taxonomy - so not all names will match as
  expected. This is _absolutely not_ easy to fix, so we are not going to try.

We are again using a regular expression to get the species names: find a group of at
least one characters that are _not_ an underscore (`[^_]+`), anchored at the start of
the string and followed by an underscore (see also [a detailed
explanation](https://regex101.com/r/LZtDhx/1)).

```{code-cell} R
# Add pure species name columns to geographic lists
monkswood_geo$sci_name <- str_extract(
  monkswood_geo$species_name, "^([^_]+)_", group=1
)
parsonage_geo$sci_name <- str_extract(
  parsonage_geo$species_name, "^([^_]+)_", group=1
)
```

We can now add the geographic confidence from the BirdNET geo model onto the species
predictions from the Perch model. We need to tell `merge()` which two columns should be
paired and specifying `all.x=TRUE` makes sure that all predictions are kept even when
the geographic model does not have a matching confidence.

```{code-cell} R
monkswood_perch <- merge(
  monkswood_perch, monkswood_geo,
  by.x="species_name",
  by.y="sci_name",
  all.x=TRUE
)
parsonage_perch <- merge(
  parsonage_perch,
  parsonage_geo,
  by.x="species_name",
  by.y="sci_name",
  all.x=TRUE
)
```

Are any species missing a geographic confidence?

```{code-cell} R
unique(monkswood_perch$species_name[which(is.na(monkswood_perch$geo_confidence))])
```

```{code-cell} R
unique(parsonage_perch$species_name[which(is.na(parsonage_perch$geo_confidence))])
```

Of course there are - the models do not share the same taxonomy. Some of the mismatches
are quite unexpected! Again we now merge and save the updated predictions:

```{code-cell} R
predictions_perch_geo <- site_merger(monkswood_perch, parsonage_perch)
head(predictions_perch_geo)
```

```{code-cell} R
write.csv(
  predictions_perch_geo,
  file.path(output_folder, "predictions_perch_geo.csv"),
  row.names=FALSE,
  quote=FALSE
)
```

## Exploring the predictions

The first thing to note is that the full set of predictions includes chunks of audio
where no call was detected and also call detections with low call identification
confidence:

```{code-cell} R
head(predictions)
```

We can drop the audio with no calls or low confidence:

```{code-cell} R
predictions <- drop_na(predictions)
predictions <- subset(predictions, confidence > 0.7)
```

### Overall species calling counts

First, we can look at which species are reliably detected and how commonly they call
across the two sites.

```{code-cell} R
# Calculate number of calls per species per site
call_counts <- predictions %>%
  group_by(site) %>%
  count(common_name, sort=TRUE)

# Plot call counts by species, stacking by site.
ggplot(call_counts, aes(fill=site, y=n, x=reorder(common_name, n))) +
  geom_bar(position="stack", stat="identity")+
  coord_flip() +# Changes the axes
  labs(y = "Frequency")+
  labs(x = "Species")
```

### Species community matrix

We can use the call counts to build a community matrix for the two sites. This basically
rearranges the data into a site by species matrix, filling in zeros for species that are
absent from a site. It is easier to see the results by using `t()` to transpose the
community matrix:

```{code-cell} R
call_counts_matrix <- xtabs(n ~ site + common_name, call_counts)

# Show a transposed species by site matrix
t(call_counts_matrix)
```

We can visualise presence absence by converting that matrix back into a data frame:

```{code-cell} R
presence_absence <- as.data.frame(call_counts_matrix)
presence_absence$present <- ifelse(presence_absence$Freq > 0, "present", "absent")

# Create the plot, where green is present and red is absent
ggplot(presence_absence, aes(x = site, y = common_name, fill = present)) +
  geom_tile(color = "white") +
  scale_fill_manual(values = c("red3", "limegreen")) +
  theme_classic() +
  theme(axis.text.y = element_text(size = 6),
        axis.text.x = element_text(angle = 0, hjust = 0.5, size = 12),
        legend.position = "none", panel.grid = element_blank()) +
  labs(x = "Site", y = "Species") +
  theme(axis.title = element_text(size = 14),
        strip.text = element_text(size = 12))
```

### Species diversity indices

We can calculate species diversity indices using the `vegan` package to look at
differences between sites. Note that here we are assuming that call count is a
reasonable proxy for the number of individuals of species at the sites.

```{code-cell} R
# Calculate diversity and species number in each site from the community matrix
site_diversity <- data.frame(
    site = rownames(call_counts_matrix),
    shannon_diversity = diversity(call_counts_matrix),
    n_species = specnumber(call_counts_matrix)
)

site_diversity
```

### Temporal patterns

We can group calls by the time of the recording (not the actual time of the call itself)
in order to look at temporal trends of call activity through the dawn chorus:

```{code-cell} R
# The summarise command creates a new activity field containing the count of calls
# within site and time groupings
activity_data <- predictions %>%
  group_by(site, time) %>%
  summarise(activity = n(), .groups = 'drop')
```

We can then visualise the call activity through time:

```{code-cell} R
activity_plot <- ggplot(
    activity_data, aes(x = time, y = activity, colour=site, group=site)
  ) +
  geom_point() +
  geom_smooth() +
  labs(y = "Activity") +
  labs(x = "Time")

activity_plot
```
