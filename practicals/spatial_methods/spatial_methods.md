---
authors:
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
short_title: Spatial Methods
---

# Spatial methods in Ecological and Evolutionary Data Science

This webpage provides one long self-paced practical that provides an introduction to key
spatial data handling and analysis techniques for use with the Ecological and
Evolutionary Data Science. This practical uses [the R programming
language](https://cran.r-project.org) to load, manipulate and analyse spatial data. See
more here on [why we use R for GIS](./why_r_for_gis.md).

There are a lot of other sites that provide information on using R for GIS:

* The core textbook for this practical is [Geocomputation with
  R](https://r.geocompx.org/) - it forms part of a broader set of resources from the
  [geocompx](https://geocompx.org/) group that provide resources for reproducible
  geographic data analysis, modeling, and visualization in several open source
  languages, also including Python and Julia.

* Another great resource is the [`rspatial` website](https://rspatial.org/index.html),
  which provides a lot of information on using `terra` and other spatial tools in R.

## Aims of the the practical

The practical aims to:

* Provide you with some high quality spatial datasets for the Silwood and NHM sites that
  provide additional information that you can use to develop your hypotheses in your
  coursework for the module.

* Run through most of the major GIS techniques that you will need to use to integrate
  raster and vector datasets in order to get to a final dataset addressing your
  hypotheses.

* Provide *simple* plotting options using the basic R graphics commands. For more
  advanced mapping, see the ["Making maps with R"](https://r.geocompx.org/adv-map)
  chapter in "Geocomputation with R".

## How to use the practical

:::{admonition} Setup check
Check the [setup instructions](../setup.md): have you installed the data and required
libraries for this practical.
:::

This practical is self-paced: work through it at your own speed and ask questions as
needed! It builds up and then saves a set of datasets that you can use in your
assessment, so you will need to:

1. Create a new R script file to run the practical analyses.

1. Copy example code from the practical into your script and run it from your script.

1. Check you understand what the code is doing - add extra comments, ask questions.

1. The practical contains exercises where you are asked to use previous examples as a
   guide to write and run your own code. Write your solution into your script file and
   again add comments for when you come back to it!

1. The practical contains solutions for all the exercises, but do try and solve them
   yourself.

1. At the end of the practical, you should have:

   * A set of GIS data files that allow you to add further environmental context to the
     outputs of the sensor data exercises.
   * A complete script that builds up those files from the original source data.

## Required packages

We will need to load the following packages:

```{code-cell} r
:tags: [remove-stderr]
library(terra) # core raster GIS package
library(sf) # core vector GIS package
library(rcartocolor) # plotting
library(rpart) # classification models
```

You will see a whole load of package loading messages about GDAL, GEOS, PROJ which are
not shown here. Don't worry about this - they are not errors, just R linking to some key
open source GIS toolkits.

## Spatial datasets

We will be using a number of different datasets in both vector and raster format, at a
range of resolutions. They are not all in the same projection and so we will need to
supply coordinate system details. These can be very complex, but fortunately the [EPSG
database](https://epsg.io/) provides a set of consistent codes that can be use to
specify coordinate systems.

We will first load the locations of some sampling location for Silwood Park, which are
provided as GPS point location data in the WGS84 projection
([EPSG:4326](https://epsg.io/4326)) with coordinates in degrees:

* The [Ecological Fractal Network](https://ecofracnetwork.github.io/) sites for Silwood
  Park.
* A set of monitored Blue tit nest box sites at Silwood (222 sites)

We will then load additional data files in a wide range of formats. The following
datasets are all downloaded from the [Edina Digimap](https://digimap.edina.ac.uk/)
system. This is a UK national GIS resource for higher education, which you should be
able to use for any UK based GIS whilst you are at the college using your college
credentials. All of these datasets use the the OSGB36 / British National Grid projected
coordinate system ([`EPSG:27700`](https://epsg.io/27700)), with units in metres.

* Aerial photography: RGB raster data at 25cm resolution with a single 3 x 3 km pane
  each of the two sites.
* The Ordnance Survey (OS) Terrain 5 digital elevation dataset: raster data at 5m
  resolution with 2 pairs of 5 x 5 km panes for each site.
* The CEH LandCover Map 2024: a raster land cover classification map with a single 3 x 3
  km pane for each site.
* The OS VectorMap Local dataset: two 5 x 5 km panes of vector data for each site.

There are then two final datasets:

* Satellite data from the Sentinel 2 L2A product at a range of resolutions, using the
  [Universal Transverse Mercator
  system](https://en.wikipedia.org/wiki/Universal_Transverse_Mercator_coordinate_system).
  This projection uses multiple zones for different parts of the planet and the UK data
  is in UTM zone 30N ([EPSG code `EPSG:32630`](https://epsg.io/32630)), with units of
  meters.

* The GPS route for Silwood Christmas (Silmas) fun run and walking route. This is again
  in WGS84 projection.

The sections below show how to load each dataset.

### Ecological fractal network sites

The EFN sites for Silwood are saved as a CSV file, providing site names and the latitude
and longitude of each site. This is vector point data: precise locations from GPS
associated with additional attributes - these are just the site names in this case, but
could have more attributes.

* The data is first loaded as a data frame from a simple CSV file.

* We then need to convert the data to an `sf` (simple features) object. This is very
  like a normal R data frame, but contains an additional `geometry` field that contains
  the vector data geometries and the coordinate system. This is done using the
  `sf::st_sf` function to set the CSV fields that contain the point coordinates.

```{code-cell} r
# Load the data from the CSV file
efn_sites <- read.csv("../data/spatial_methods/Silwood_EFN_sites.csv")

# Convert to an sf object by setting the fields containing coordinate data and
# the projection of the dataset
efn_sites <- st_as_sf(
  efn_sites,
  coords = c("longitude", "latitude"),
  crs = "EPSG:4326"
)
```

We can look at the structure of the new `sf` object:

```{code-cell} r
print(efn_sites)
```

### Nest boxes

The locations of the Silwood blue tit nest boxes were also recorded using GPS. This is a
long-term dataset and these data have already been processed into specific GIS format:
the widely used [shapefile format](https://en.wikipedia.org/wiki/Shapefile). The
`sf::st_read` function is used to read existing GIS format files directly into an `sf`
object.

```{code-cell} r
nest_boxes <- st_read("../data/spatial_methods/NestBoxes/NestBoxes.shp")
```

As you can see from the output above, loading a GIS file using `sf::st_read` produces
quite a lot of information. This practical handout will generally hide that to keep the
page size down. This `sf` object contains more attributes but has basically the same
structure as the fractal sites.

```{code-cell} r
print(head(nest_boxes))
```

```{admonition} Shapefile - not one file!
:class: danger

Confusingly, a **shapefile dataset is not a single file** - a shapefile dataset consists
of a set of related files with the same shared file name and a range of file type
suffixes (`.shp`, `.dbf`, `.shx` and `.prj` are the core subfiles but other suffixes are
common). You **must keep all of these files together**, or the dataset will not load
correctly.
```

### Aerial photography

This raster dataset provides a 3km by 3km pane of 25cm resolution [aerial photography
imagery](https://digimap.edina.ac.uk/aerial) for Silwood Park in the projection used for
the [British National Grid (BNG, EPSG:27700)](https://epsg.io/27700). These files are
provided as GeoTIFF data files - these are essentially just [standard TIFF image
files](https://en.wikipedia.org/wiki/TIFF) but contain metadata that provides the
spatial context of each pixel in the image and the projection information.

Raster data can be loaded using the `terra::rast` function.

```{code-cell} r
silwood_aerial <- rast('../data/spatial_methods/aerial/silwood_aerial.tiff')
```

Printing out one of those files shows the spatial information of the raster and then a
table showing the names of the bands in the raster and their range. These files contain
three bands to provide RGB imagery.

```{code-cell} r
print(silwood_aerial)
```

### OS Terrain 5

These raster datasets provide continuous elevation data at 5m resolution from the
[Ordnance Survey Terrain 5 Digital Terrain Map (DTM)
dataset](https://www.ordnancesurvey.co.uk/products/os-terrain-5). The data comes in 5km
panes: because Silwood falls across two adjoining panes, there are two files to load.

```{admonition} Aside: coordinates in the British National Grid
:class: tip

The odd file names come from the British National Grid mapping system. The code `SU96NE`
indicates the north east quadrant of a 10 x 10 km cell that is found 9 cells east and 6
cells north within the 100 x 100 km `SU` cell. The `SU` cell itself is one of 25 cells
within the 500 x 500 km `S` cell. You can add more digits to give more resolution. An 8
digit grid reference has a 10 metre precision: the Hamilton building is at
`SU 94696871`.

See [here for more details](<https://digimap.edina.ac.uk/help/our-maps-and-data/bng/>).
```

These files are `ASC` format files - a very simple text based format that contains the
cell coordinates but *not* the projection metadata, so we need to add that information.

```{code-cell} r
# Load the DTM data from ASC format files
silwood_dtm_SU96NE <- rast("../data/spatial_methods/dtm_5m/SU96NE.asc")
silwood_dtm_SU96NW <- rast("../data/spatial_methods/dtm_5m/SU96NW.asc")
```

If we look at one of those datasets, you can see that the cell coordinates, resolution
and overall dataset size have been set but that the `coord. ref` attribute is empty.

```{code-cell} r
# Look at the object data
silwood_dtm_SU96NE
```

We need to set the projection manually using the `terra::crs` function and then check
that the attribute has been set.

```{code-cell} r
# Set the projection information for the DTM datasets
crs(silwood_dtm_SU96NE) <- crs(silwood_dtm_SU96NW) <- "EPSG:27700"

# Print the modified dataset
silwood_dtm_SU96NE
```

### CEH Land Cover

The Centre for Ecology and Hydrology produces a UK wide land cover map at 10 metre
resolution. The datasets here are taken from the most recent [Land Cover Map
2024](https://catalogue.ceh.ac.uk/documents/5af9e97d-9f33-495d-8323-e57734388533). The
full dataset is very large (2.3 GB), so we're loading 3 x 3 km subset for Silwood Park.

This raster data provides categorical data - each cell is assigned a land cover category
using a classification of multi-band spectral data from satellites onto the spectral
signatures of known training sites. Each cell is assigned to the category with training
signatures that most closely match the spectral signature of the cell.

```{code-cell} r
# Load the land cover map datasets
silwood_LCM <- rast("../data/spatial_methods/lcm_2024/Silwood_LCM2024.tiff")

# Look at the raster details
print(silwood_LCM)
```

The LCM2024 files contain **two raster bands**. The first band is a numeric code giving
the land cover category. The second band give the probability of the cell having that
land cover type, based on the underlying classification. As loaded, these values are
just numeric, so if we plot the data, we will get two continuous colour legends:

```{code-cell} r
plot(silwood_LCM)
```

We can add category labels and better category colours to make the data easier to use.
The labels and some colours are defined in a separate CSV file:

```{code-cell} r
lcm_info <- read.csv("../data/spatial_methods/lcm_2024/LCM2024_info.csv")

# Set the band names, the category code labels and the colour tables
coltab(silwood_LCM) <- lcm_info[c("value", "color")]
levels(silwood_LCM) <- lcm_info[c("value", "label")]
names(silwood_LCM) <- c("LandCover", "Certainty")
```

Now we can now plot a map that has actual category labels:

```{code-cell} r
plot(silwood_LCM["LandCover"])
```

And look at the frequencies of the different categories using the `terra::freq`
function:

```{code-cell} r
silwood_LCM_freq <- freq(silwood_LCM["LandCover"])
print(silwood_LCM_freq)
```

We can also use the data within raster layers with other non-spatial data exploration
techniques. For example, we can look at the distribution of cell certainties associated
with each category. The plot includes categories used in the LCM but not assigned to any
cells in the Silwood subset.

```{code-cell} r
par(mar = c(4, 12, 1, 1))

# Plot cell assignment certainties as a function of land cover category
boxplot(
  silwood_LCM["Certainty"],
  silwood_LCM["LandCover"],
  las = 1,
  ylab = "",
  horizontal = TRUE,
  main = "Silwood",
  xlab = "Certainty"
)
```

### OS VectorMap Local

The [Ordnance Survey VectorMap
Local](https://www.ordnancesurvey.co.uk/products/os-vectormap-local) dataset provides
very high precision vector data on spatial features in the UK. These files are saved in
the [GeoPackage file format (`.gpkg`)](https://en.wikipedia.org/wiki/GeoPackage). As
with the Terrain 5 data, we need two 5 x 5 km panes of data from Edina Digimap to cover
the site.

A GeoPackage file can contain multiple vector datasets in a single file: these are
usually called "layers" and so you will typically load one layer at a time. The code
below uses the `sf::st_layers` command to show the available layers within one of the
VML datasets.

```{code-cell} r
print(st_layers("../data/spatial_methods/VML/vml-su96ne.gpkg"))
```

We can then use the `sf::st_read` function to read specific different layers for Silwood
Park.

```{code-cell} r
:tags: [remove-output]
# Load the two panes of VML road centrelines
vml_su96nw_roads <- st_read(
  dsn = "../data/spatial_methods/VML/vml-su96nw.gpkg",
  layer = "Road_Centreline"
)
vml_su96ne_roads <- st_read(
  dsn = "../data/spatial_methods/VML/vml-su96ne.gpkg",
  layer = "Road_Centreline"
)

# Same for VML water area
vml_su96nw_water <- st_read(
  dsn = "../data/spatial_methods/VML/vml-su96nw.gpkg",
  layer = "Water_Area"
)
vml_su96ne_water <- st_read(
  dsn = "../data/spatial_methods/VML/vml-su96ne.gpkg",
  layer = "Water_Area"
)
```

### Sentinel 2 data

The Sentinel 2 satellite mission collects spectral data from [13
bands](https://custom-scripts.sentinel-hub.com/sentinel-2/bands/) across the visible,
near infra-red and infra-red at resolutions from 10m to 60m. See the [Copernicus
Sentinel 2 data wiki](https://sentiwiki.copernicus.eu/web/sentinel-2) for more
information about the mission and data processing.

The `sentinel_2` folder contains data from a single (relatively cloud free!) scene from
the [Sentinel 2 Level 2A data
product](https://sentiwiki.copernicus.eu/web/s2-products#S2Products-Level-2AProductsS2-Products-L2Atrue)
that was downloaded using the [Copernicus data
browser](https://browser.dataspace.copernicus.eu/). The L2A data product has been
processed to remove atmospheric effects to give modelled surface reflectance values for
each band and also to add some extra calculated layers, such as true colour images (more
on this later!).

A single scene of L2A data covers roughly 110 x 110 km and contains about 1 GB of data,
so has been cropped down to Silwood Park (see [below](#cropping-rasters)). The code
below loads the four 10m resolution bands into a single raster by providing a vector of
file names to the `terra::rast` function. It also rescales the data: remote sensing data
is often stored as integer data to save file space and needs converting to actual
values, in this case by dividing by 10000.

```{code-cell} r
# Load the four 10m resolution Sentinel 2 bands for Silwood and rescale from integer
s2_silwood_10m <- rast(
  c(
    "../data/spatial_methods/sentinel_2/R10m/T30UXC_20250711T110651_B02_10m.tiff",
    "../data/spatial_methods/sentinel_2/R10m/T30UXC_20250711T110651_B03_10m.tiff",
    "../data/spatial_methods/sentinel_2/R10m/T30UXC_20250711T110651_B04_10m.tiff",
    "../data/spatial_methods/sentinel_2/R10m/T30UXC_20250711T110651_B08_10m.tiff"
  )
) /
  10000

# Name the bands
names(s2_silwood_10m) <- c("B", "G", "R", "NIR")

# Show the resulting object structure
print(s2_silwood_10m)
```

```{admonition} Exercise
The Sentinel 2 dataset directory also includes the band data sampled at 20m and 60m
resolution. The 60m bands are largely aimed at detecting water vapour and clouds, but
the 20 metre bands include red edge (`RE`), narrow near infrared (`NNIR`) and short wave
infrared (`SWIR`) data that can be useful. Use the code above as a template to generate
a raster containing Bands 5, 6, 7, 8A, 11 and 12 from the 20 meter data. Note that the
20m directory also contains downsampled data from the 10 metre bands.

The resulting objects should be called `s2_silwood_20m` and the bands should be named
`RE5`, `RE6`, `RE7`, `NNIR`, `SWIR1` and `SWIR2`.
```

:::{tip} Show solution
:class: dropdown

```{code-cell} r
# Load the six 20m resolution Sentinel 2 bands for Silwood
s2_silwood_20m <- rast(
  c(
    "../data/spatial_methods/sentinel_2/R20m/T30UXC_20250711T110651_B05_20m.tiff",
    "../data/spatial_methods/sentinel_2/R20m/T30UXC_20250711T110651_B06_20m.tiff",
    "../data/spatial_methods/sentinel_2/R20m/T30UXC_20250711T110651_B07_20m.tiff",
    "../data/spatial_methods/sentinel_2/R20m/T30UXC_20250711T110651_B8A_20m.tiff",
    "../data/spatial_methods/sentinel_2/R20m/T30UXC_20250711T110651_B11_20m.tiff",
    "../data/spatial_methods/sentinel_2/R20m/T30UXC_20250711T110651_B12_20m.tiff"
  )
) /
  10000

# Name the bands
names(s2_silwood_20m) <- c("RE5", "RE6", "RE7", "NNIR", "SWIR1", "SWIR2")
```
:::

### Silmas walk/run route

The last dataset is a [GPS Exchange Format (GPX)
file](https://en.wikipedia.org/wiki/GPS_Exchange_Format) containing the course of the
Silmas fun run and walking route. The GPX format is a commonly used format to record
routes and points from GPS devices. Again, the format holds multiple layers:

```{code-cell} r
print(st_layers("../data/spatial_methods/Silmas_Fun_Run.gpx"))
```

With GPX files, there are a fixed set of layers and they do not all contain data in this
files (0 features): we have a single linear feature in `tracks` layer, which is the
Silmas route, and then the 425 point features in the `track_points` layer, which are the
points along along that route. We will load the `tracks` layer:

```{code-cell} r
silmas_route <- st_read(
  dsn = "../data/spatial_methods/Silmas_Fun_Run.gpx",
  layer = "tracks"
)
```

## Plotting GIS data

```{hint}
These are very basic plotting tips for GIS data, but are all we need for this practical.
```

### Plotting vector data

If you plot an `sf` vector dataset, then it will generate a panel for each vector
attribute in the dataset (up to a limit!).

```{code-cell} r
plot(nest_boxes)
```

If you want to plot just one of those attributes, then you can use `[]` subsets to do
so, and R will generate a key for it.

```{code-cell} r
plot(nest_boxes['SPlocation'], key.pos = 4)
```

If you just want to plot the features geometry, then you can use `sf::st_geometry`. You
can use `add=TRUE` to overplot features and you can set the plot extent to change the
spatial area being plotted. It can be tricky to set the area of the plot so that it will
include all features. One trick here is to get the extent (or bounding box) of the
layers you want to plot and then convert them to polygons using `sf::st_as_sfc` and then
take the spatial union(`sf::st_union`) of those boxes. Long-winded but reliable!

```{code-cell} r
# Get the plot extent as the union of the bounding boxes
plot_extent <- st_union(
  st_as_sfc(st_bbox(nest_boxes)),
  st_as_sfc(st_bbox(silmas_route))
)

# Plot the nest box points and overplot the Silmas route and fractal sampling
plot(
  st_geometry(nest_boxes),
  col = "forestgreen",
  extent = plot_extent,
  axes = TRUE
)
plot(st_geometry(silmas_route), col = "blue", add = TRUE)
plot(st_geometry(efn_sites), col = "red", pch = 3, add = TRUE)
```

### Plotting raster data

If you plot a raster object, it will plot each band separately:

```{code-cell} r
# Plot the 3 bands of the silwood aerial image
names(silwood_aerial) <- c("Red", "Green", "Blue")
plot(silwood_aerial, nc = 3)
```

If you instead want to combine image bands to create a three colour image, then the
`terra::plotRGB` can be used to combine 3 bands to generate a colour composite image.
The `silwood_aerial` image contains the three RGB bands in the correct order, so we can
simply plot it:

```{code-cell} r
# Plot the silwood aerial data using the default settings
plotRGB(silwood_aerial)
```

If we want to do the same thing with the RGB data from the Sentinel 2 data then we need
to adjust the command to give the bands in the right order and also to set the maximum
scale of the values across the bands.

```{code-cell} r
# Plot the Sentinel data, setting the bands and scale
plotRGB(s2_silwood_10m, r = 3, g = 2, b = 1, scale = 0.80)
```

In fact, the L2A Sentinel 2 product provides a True Colour Image (TCI) that orders and
scale the RGB bands to give something closer to expected colour. This can be used with
the default settings.

```{code-cell} r
# Load the L2A TCI image for Silwood and plot using defaults.
s2_silwood_tci <- rast(
  "../data/spatial_methods/sentinel_2/R10m/T30UXC_20250711T110651_TCI_10m.tiff"
)
plotRGB(s2_silwood_tci)
```

Alternatively, you can set different bands as inputs to give a "false-colour image". One
common usage is a [false colour
infrared](https://custom-scripts.sentinel-hub.com/custom-scripts/sentinel-2/false_color_infrared/)
image, which swaps from the `[R, G, B]` bands to `[NIR, R, G]`. This kind of imagery is
very good at pulling out differences between vegetation (bright red), water (dark) and
urban areas and bare ground (tan or grey).

```{code-cell} r
# Plot the Sentinel data, setting the bands and scale
plotRGB(s2_silwood_10m, r = 4, g = 3, b = 2, scale = 0.8)
```

## Reprojecting spatial data

We now have a large number of different datasets, but they are not all in the same GIS
projection. We cannot use the datasets together until they use the same coordinate
system. We will use the "OSGB 1936 / British National Grid" (or BNG) projection for all
of the rest of the practical. It is a projected coordinate system, which means we can
use metres to measure distances, and it is also the standard mapping system for the UK.

### Reprojecting vector datasets

It is relatively easy to reproject vector datasets: all of the features in a vector
dataset are built up from pairs of point. Reprojection is therefore just a matter of
recalculating the coordinates in the new projection - the underlying equation might be
complex but we are just moving points between two systems.

We can show the current range of coordinates for a dataset by looking at the **extent**
of the data before.

```{code-cell} r
# Show the extent of the sensor locations in the current WGS84 projection
ext(efn_sites)
```

The `sf::st_transform` function can then be used to transform data from one projection
to another.

```{code-cell} r
# Convert the WGS84 vector datasets to BNG
efn_sites <- st_transform(efn_sites, crs = "EPSG:27700")
nest_boxes <- st_transform(nest_boxes, crs = "EPSG:27700")
silmas_route <- st_transform(silmas_route, crs = "EPSG:27700")

# Show the new extent
ext(efn_sites)
```

### Reprojecting raster datasets

This is more involved than reprojecting vector data. You have a series of raster cell
values in one projection and then want to insert representative values into a set of
cells on a different projection. The borders of those new cells could have all sorts of
odd relationships to the current ones.

We can show the issue by showing how two raster grids compare:

* A 200 m resolution grid using the extent of the BNG projection datasets for Silwood
  (red cells).
* A very similar 200m grid taken from the extent of the Sentinel 2 data in the UTM30N
  projection for the same site and then reprojected into the BNG (grey cells)

Note that we *cannot* show this using raster data - this is kind of the point, raster
data is constrained to appearing as regular pixels on one coordinate system. What we can
do is make *vector representations* of two raster grids and then project one grid into
the other coordinate system to show where the pixels would be.

The code to do this is a bit tangential to the practical, but do have a look if you are
interested!

```{code-cell} r
:tags: [hide-input]
# Create a BNG raster at 200m resolution for the study site
grid_BNG <- rast(ext(silwood_aerial), res = 200, crs = "EPSG:27700")
# Convert to an sf polygon dataset of grid cells
grid_BNG <- st_as_sf(as.polygons(grid_BNG))

# Create a UTM30N raster at 200 m resolution for the study site
grid_UTM30N <- rast(ext(s2_silwood_10m), res = 200, crs = "EPSG:32630")
# Convert to an sf polygon dataset _and_ then transform to BNG
grid_UTM30N <- st_as_sf(as.polygons(grid_UTM30N))
grid_UTM30N_in_BNG <- st_transform(grid_UTM30N, "EPSG:27700")

# Plot the two sets of grid cells over each other
plot(st_geometry(grid_UTM30N_in_BNG), reset = FALSE, border = "grey")
plot(st_geometry(grid_BNG), border = 'red', add = TRUE)

# Add coordinates on the axes
axis(1)
axis(2)
```

As you can see, even when the resolutions are the same, there is no neat one-to-one
relationship between the two sets of cells: the axes of the two grids are not exactly
parallel and the coordinates of the cell boundaries are not the same.

The `terra::project` function both **converts the coordinates** from one projection to
another and **resamples the data** from one grid to another. There are various methods
to carry out resampling - see the `method` details in `?project` but they basically fall
into two groups:

* Most are interpolations methods for getting a representative **continuous value** for
  each cell from the data in the original raster grid. They range from simple `average`
  values of intersecting cells, to more complex polynomials and splines (e.g `cubic`)
  that use a moving window of a neighbourhood of cells to construct an estimate for the
  new cell.

* Other approaches select a single value from the source grid: the `near` method takes
  the value from the source raster cell closest to the centre of the new cell, and the
  `mode` value takes the modal value of the set of overlapping cells. Both of these
  approaches are intended for use with categorical raster data, where it makes no sense
  to interpolate values between category codes.

To use the `terra::project` function, you need to provide a raster with the target
resolution and projection to use as a template. To reproject the Sentinel 2 data, we can
simply use the Land Cover map datasets, which are also have a 10m resolution and have
been cropped to the study area.

```{code-cell} r
s2_silwood_10m <- project(s2_silwood_10m, silwood_LCM, method = "cubic")
```

```{admonition} Exercise
Repeat this reprojection for the 20 metre resolution Sentinel 2 dataset that you created
earlier (`s2_silwood_20m`). We do not have an existing BNG raster dataset at this
resolution, so you will need to create a new empty one to use as a template.
```

:::{tip} Show solution
:class: dropdown

```{code-cell} r
# Make 20 metre resolution template
silwood_template_20m <- rast(ext(silwood_aerial), res = 20, crs = "EPSG:27700")

# Reproject S2 20m bands into BNG
s2_silwood_20m <- project(
  s2_silwood_20m,
  silwood_template_20m,
  method = "cubic"
)
```
:::

## Manipulating raster data

Even once you have raster datasets in the same resolution, it is common to want to
manipulate them to get multiple datasets into the same extent and resolution. This
section covers:

* upscaling and downscaling raster resolution,
* joining adjacent raster tiles into a single dataset,
* combining raster bands for datasets with the same extent and resolution, and
* cropping datasets to a smaller extent.

### Changing raster resolution

If you want to change the resolution or grid of an existing raster grid **without
changing the projection** then you there are a few options:

* If you want to change the grid resolution by a simple factor while keeping the same
  basic grid cell alignments and extent, then you can use the `terra::aggregate` and
  `terra::disagg` functions.

* If you need to change the grid to a raster resolution that is not a simple factor or
  need to move the cell boundaries to match another dataset, then you will need the
  `terra::resample` function. This functions much like `terra::project` without the
  coordinate transformation, and has the same methods for resampling onto the new grid.

Here, we will use disaggregation to resample the 20 metre resolution Sentinel 2 bands to
10 metre resolution. We will use `method=bilinear` which uses a simple linear model to
assign new cell values; the alternative `method=near` would simply duplicate the value
from the nearest coarser resolution cell into each of the smaller cells.

```{code-cell} r
s2_silwood_20m_at_10m <- disagg(s2_silwood_20m, fact = 2, method = "bilinear")
```

We can use the `terra::res` function to show the resolutions of the two versions.

```{code-cell} r
print(res(s2_silwood_20m))
print(res(s2_silwood_20m_at_10m))
```

```{admonition} Stretch goal: projecting Sentinel 2 to 10m resolution
:class: tip

We could also have got the 20 metre resolution Sentinel 2 bands resampled to 10 metres
using only the `terra::project` function. See if you can generate
`s2_silwood_20m_direct_to_10m` and `s2_nhm_20m_direct_to_10m` using only that function.
```

:::{tip} Show solution
:class: dropdown

```{code-cell} r
:tags: [skip-execution]
# It is actually very easy - we can just use the existing 10m CEH Land Cover Map
# datasets as the resampling template.
s2_silwood_20m_direct_to_10m <- project(
  s2_silwood_20m,
  silwood_LCM,
  method = "cubic"
)
```
:::

### Mosaicing rasters

We can **mosaic** the two panes of Terrain 5 data for each site from two 5km panes into
a single rectangle of data. The two panes are side by side for Silwood and one above the
other for the NHM. The plot below shows the 5 x 5 km extent of the two panes. The figure
also shows the 3 x 3 km extent of the other data sources - as you can see it overlaps
the Terrain 5 panes for both sites, which is why we needed to load two panes.

```{code-cell} r
:tags: [remove-input]
options(repr.plot.height = 4)

# Calculate the union of the extents of the two rasters
silwood_dtm_extent <- union(ext(silwood_dtm_SU96NE), ext(silwood_dtm_SU96NW))

# Plot the extent of the first raster, but using the extent of both datasets
plot(
  ext(silwood_dtm_SU96NE),
  border = "blue",
  ext = silwood_dtm_extent,
  main = "Silwood"
)

# Get the middle coordinates of the raster and add a label. The `xFromCol` and
# `yFromRow` functions extract the X and Y coordinates of cell centres from the
# raster and `mean` then gives the centre of the raster image.
text(
  x = mean(xFromCol(silwood_dtm_SU96NE)),
  y = mean(yFromRow(silwood_dtm_SU96NE)),
  labels = "SU96NE",
  col = "blue"
)

# Use `add=TRUE` to add the extent of the second raster and add the label
plot(ext(silwood_dtm_SU96NW), border = "red", add = TRUE)
text(
  x = mean(xFromCol(silwood_dtm_SU96NW)),
  y = mean(yFromRow(silwood_dtm_SU96NW)),
  labels = "SU96NW",
  col = "red"
)

# Finally add the extent of the other raster datasets
plot(ext(silwood_aerial), border = "black", add = TRUE)
```

:::{note} Show source code for plot
:class: dropdown

The plot above uses a few useful plotting tricks for spatial data:

* changing the spatial extent of the plot to include more than one dataset,
* adding multiple layers to a spatial plot, and
* using coordinates to add text.

You do not need to know these details for the practical, but this might be something to
come back to and look at.

```{code-block} r
options(repr.plot.height = 4)

par(mfrow = c(1, 2))

# Calculate the union of the extents of the two rasters
silwood_dtm_extent <- union(ext(silwood_dtm_SU96NE), ext(silwood_dtm_SU96NW))

# Plot the extent of the first raster, but using the extent of both datasets
plot(
  ext(silwood_dtm_SU96NE),
  border = "blue",
  ext = silwood_dtm_extent,
  main = "Silwood"
)

# Get the middle coordinates of the raster and add a label. The `xFromCol` and
# `yFromRow` functions extract the X and Y coordinates of cell centres from the
# raster and `mean` then gives the centre of the raster image.
text(
  x = mean(xFromCol(silwood_dtm_SU96NE)),
  y = mean(yFromRow(silwood_dtm_SU96NE)),
  labels = "SU96NE",
  col = "blue"
)

# Use `add=TRUE` to add the extent of the second raster and add the label
plot(ext(silwood_dtm_SU96NW), border = "red", add = TRUE)
text(
  x = mean(xFromCol(silwood_dtm_SU96NW)),
  y = mean(yFromRow(silwood_dtm_SU96NW)),
  labels = "SU96NW",
  col = "red"
)

# Finally add the extent of the other raster datasets
plot(ext(silwood_aerial), border = "black", add = TRUE)
```
:::

We use the `terra::mosaic` function to combine these two panes into a single dataset.
There is also the `terra::merge` function: this is used to combine aligned raster
datasets that are not simply neatly adjoining tiles. It also make life easier if we
update these datasets so they use the same raster layer name - they currently are named
by BNG grid pane.

```{code-cell} r
# Mosaic the two Terrain 5 panes into a single dataset
silwood_dtm <- mosaic(silwood_dtm_SU96NE, silwood_dtm_SU96NW)

# Update the raster layer name
names(silwood_dtm) <- "Elevation"
```

We can check the extents to show what happened - the new Silwood terrain dataset now has
a 10km extent in the X dimension.

```{code-cell} r
print(ext(silwood_dtm_SU96NE))
print(ext(silwood_dtm_SU96NW))
print(ext(silwood_dtm))
```

### Combining raster bands

We can also combine rasters with the same resolution and grid to add more bands onto an
existing dataset. We can do this to create a new Sentinel 2 dataset that includes the
original 10 metre resolution bands and the 20 metre bands that we resampled to 10
metres. The `terra` package takes the standard `c()` function for combining R vectors
and lists and extends that to join raster layers by band.

```{code-cell} r
# Combine the S2 10m bands with the resampled 20 m bands.
s2_silwood_10m <- c(s2_silwood_10m, s2_silwood_20m_at_10m)
```

(cropping-rasters)=

### Cropping rasters

You can reduce the size of a raster dataset to a particular area of interest using the
`terra::crop` function. We will use this to extract the 3km area of interest from the
newly mosaiced datasets. All we need to provide is another dataset that has the required
extent.

```{code-cell} r
# Crop the mosaiced DTM data to the 3km area of interest.
silwood_dtm <- crop(silwood_dtm, silwood_aerial)
```

We can again check the extents of the resulting grids to check that they match:

```{code-cell} r
# Crop the mosaiced DTM data to the 3km area of interest.
print(ext(silwood_dtm))
print(ext(silwood_aerial))
```

## Manipulating vector data

Vector data manipulation is generally either to merge two datasets or to crop data to a
smaller spatial extent.

### Merging vector data

Vector data is easier to merge in some ways: because the coordinates are recorded as
sets of point forming features, you don't have to worry about cell alignment or
resolution. However, to merge a set of spatial features:

* The two datasets have to have the same attributes: the data associated with each
  feature needs to match.
* The two datasets have to be in the same projection.

Provided these two things are true, then merging two vector datasets is basically the
same as binding together the rows of two data frames with the same structure. The `sf`
package provides a version of the `rbind` function that joins two `sf` objects, and we
can use this to combine the two VML panes.

```{code-cell} r
# Combine the road and water vector panes
silwood_VML_roads <- rbind(vml_su96ne_roads, vml_su96nw_roads)
silwood_VML_water <- rbind(vml_su96ne_water, vml_su96nw_water)
```

If we plot the extents of the new combined data (grey) and the source panes (red and
blue) for Silwood, you can see that the panes are not neatly aligned with actual BNG
grid cell bounds used by the elevation data (dashed panes). Raster cells by definition
fall onto a neat grid, but vector features cross boundaries and it is common for
datasets to include features that fall outside the strict pane boundaries.

```{code-cell} r
# Merged data
plot(st_as_sfc(st_bbox(silwood_VML_roads)), border = 'grey', lwd = 4)

# SU96NW panes of vector (solid) and raster (dashed) data
plot(st_as_sfc(st_bbox(vml_su96nw_roads)), border = 'blue', add = TRUE)
plot(
  st_as_sfc(st_bbox(silwood_dtm_SU96NW)),
  border = 'blue',
  add = TRUE,
  lty = 2
)

# SU96NE panes of vector (solid) and raster (dashed) data
plot(st_as_sfc(st_bbox(vml_su96ne_roads)), border = 'red', add = TRUE)
plot(
  st_as_sfc(st_bbox(silwood_dtm_SU96NE)),
  border = 'red',
  add = TRUE,
  lty = 2
)
```

### Cropping vector data

We can crop the VML data down to the study site using the `sf::st_crop` function. It is
usually faster and easier to reduce datasets to only the focal area you are working
with.

```{code-cell} r
# Crop the two vector datasets
silwood_VML_roads <- st_crop(silwood_VML_roads, silwood_aerial)
silwood_VML_water <- st_crop(silwood_VML_water, silwood_aerial)
```

We can now create a simple plot overlaying the vector roads and water over the top of
the digital elevations maps, again using `sf::st_geometry` to just show the geometries
of the vector features.

```{code-cell} r
plot(silwood_dtm, col = grey.colors(20), main = "Silwood")
plot(st_geometry(silwood_VML_roads), col = "firebrick", add = TRUE)
plot(
  st_geometry(silwood_VML_water),
  col = "cornflowerblue",
  border = NA,
  add = TRUE
)
```

<!--

### Vector operations

within, voronoi etc?

```{code-cell} r
within_25 <- st_within(nest_boxes, nest_boxes_25, sparse=FALSE)
n_within_25 <- colSums(within_25)
```
 -->

## Raster calculations

A layer in a continuous raster dataset is basically just a large numeric matrix. This
means you can use raster layers in equations to calculate new composite indices that
emphasize different parts of the spectral signal. There are a very large number of
remote sensing indices and the [Sentinel-Hub scripts
site](https://custom-scripts.sentinel-hub.com/custom-scripts/sentinel/sentinel-2/) is a
good site to explore formulae for a wide range of options. Here we will look at two
simple vegetation indices.

### NDVI

The normalised difference vegetation index (NDVI) is defined as:

$$ NDVI = \frac{\text{NIR} - \text{RED}}{\text{NIR} + \text{RED}} $$

where NIR is band data for the near infrared and RED is band data in the red spectrum,
which are Sentinel 2 bands B8 and B4. The index returns values from -1 (water) through 0
(rock and bare ground) to 1 (rainforest). See [the Sentinel-Hub NDVI script page for
more details](https://custom-scripts.sentinel-hub.com/sentinel-2/ndvi/).

```{code-cell} r
# Calculate the NDVI index
ndvi_silwood <- (s2_silwood_10m[["NIR"]] - s2_silwood_10m[["R"]]) /
  (s2_silwood_10m[["NIR"]] + s2_silwood_10m[["R"]])
# Rename the single band
names(ndvi_silwood) <- "NDVI"

# Plot the NDVI index data
plot(ndvi_silwood)
```

### EVI

The enhanced vegetation index (EVI) is very similar but includes scaling factors and
uses the Blue band (Sentinel B2) to improve how well the index captures vegetation. The
scale again extends from -1 to 1. See [the Sentinel-Hub EVI script page for more
details](https://custom-scripts.sentinel-hub.com/sentinel-2/evi/).

$$ EVI = 2.5 \cdot \left( \frac{\text{NIR} - \text{RED}} {\text{NIR} + 6 \cdot
\text{RED} - 7.5 \cdot \text{BLUE} + 1} \right) $$

```{code-cell} r
evi_silwood <- 2.5 *
  (s2_silwood_10m[["NIR"]] - s2_silwood_10m[["R"]]) /
  (s2_silwood_10m[["NIR"]] +
    6 * s2_silwood_10m[["R"]] -
    7.5 * s2_silwood_10m[["B"]] +
    1)

# Rename the single band
names(evi_silwood) <- "EVI"
```

Now we can plot an EVI maps.

```{code-cell} r
# Plot the EVI index data
plot(evi_silwood)
```

## Sampling from raster datasets

A common need in spatial analysis is to get values from raster arrays for locations: for
example, what are the EVI values at the nest box locations, or what are the heights of
the fractal network sites. We can do this using the `terra::extract` function, which
takes a raster and a vector dataset and returns the cell values under the vector
features.

### Point features

With point features this is very easy - you get the values under each point.

```{code-cell} r
# Extract the EVI values under the nest boxes
nest_box_evi <- extract(evi_silwood, nest_boxes)
hist(nest_box_evi$EVI)
```

```{code-cell} r
# Extract the heights at the two sites
efn_site_elevations <- extract(silwood_dtm, efn_sites)
efn_sites$elevation <- efn_site_elevations$Elevation
head(efn_sites)
```

### Line features

You might also want to know what the values under a line feature are: either because you
want a distribution of those values, or possible because you want a sequence of values
*along* the feature. These two things are different - we'll look at them using the
Silmas walk/run route.

If we just use extract with the line features, then `terra::extract` returns the values
of all of the cells that the line touches. The values are not in sequence along the line
feature - they are just all the values it touches. We can see the cells that are being
selected by **rasterising** the route.

```{code-cell} r
# Extract the heights under the Silmas route
silmas_heights <- extract(silwood_dtm, silmas_route, xy = TRUE)

par(mfrow = c(1, 2))
# Convert the Silmas route into a raster to show the sampled cells
silmas_route_raster <- rasterize(silmas_route, silwood_dtm)
plot(silwood_dtm, col = grey.colors(20))
plot(silmas_route_raster, col = "red", add = TRUE, legend = FALSE)

# Show the height distribution of all the cells that the route crosses
hist(
  silmas_heights$Elevation,
  xlab = "Elevation of Silmas route cells (m)",
  main = ""
)
```

If you want to get a *sequence of values along a linear feature* then you need to
extract the values in order. To do this, you need to convert the linear feature to
points by **casting** it to the simpler feature type. This gives us a warning that
basically just says that it is assigning the attributes for the whole linear feature to
each and every point, and that might not be sensible. If the points are very spaced out,
you can use `sf::st_segmentize` to interpolate more points along the feature.

```{code-cell} r
silmas_points <- st_cast(silmas_route, "POINT")
```

We can now use `terra::extract` on the points to get the heights in sequence. We can
also use Pythagoras' theorem to get the cumulative distance along the route from the
coordinates.

```{code-cell} r
# Get the height of each GPS point along the route
silmas_heights <- extract(silwood_dtm, silmas_points)

# Get the coordinates of the points and use Pythagoras to ge the distance.
coords <- as.data.frame(st_coordinates(silmas_points))
coords$distance <- c(0, sqrt(diff(coords$X)**2 + diff(coords$Y)**2))
coords$total_distance <- cumsum(coords$distance)
coords$height <- silmas_heights$Elevation

# Plot the height profile of the Silmas walk
plot(height ~ total_distance, data = coords, type = "l")
```

### Polygon features

It is extremely common to want to get a distribution or summary statistic of raster
values within a polygon feature: for example, what is the average elevation within 25
metres of each of the fractal network sites? The first thing to do is to get polygons
that form a 25m radius circle around each site using the `sf::st_buffer` function.

```{code-cell} r
# Get 25m radius polygons around the fractal network points
efn_sites_25 <- st_buffer(efn_sites, 25)

# Plot the resulting buffers over the elevation data
efn_extent <- ext(efn_sites_25)
plot(silwood_dtm, ext = efn_extent)
plot(st_geometry(efn_sites), pch = 4, add = TRUE)
plot(st_geometry(efn_sites_25), add = TRUE)
```

You can use `sf::st_buffer` with any features to get polygons extending out from the
feature, and you can in fact use negative distances to get polygons *within* existing
polygons. We can then use the polygon features with `terra::extract` to get a data frame
of the values from the digital elevation map associated with each EFN site location.

```{code-cell} r
# Get the values within the 25m buffer for each sensor location,
silwood_efn_heights <- extract(silwood_dtm, efn_sites_25)

# How many values per site? This should be roughly (pi * 25^2) / (5^2) but the
# precise number will vary as it depends on how the buffers align with cell boundaries
table(silwood_efn_heights$ID)
```

Note that the `extract` function labels the extract variables using the *row index* of
the features in the vector inputs. We will come back to this below.

```{code-cell} r
# Height variation between sensors
boxplot(Elevation ~ ID, data = silwood_efn_heights)
```

We can use this data to look at adding new data into vector datasets: we can then export
a GIS dataset with mean and variance in elevation within 25 metres of each EFN site.

```{code-cell} r
# First calculate mean and variance by site
efn_mean_height <- with(
  silwood_efn_heights,
  aggregate(Elevation ~ ID, FUN = "mean")
)
names(efn_mean_height) <- c("ID", "mean_25m_elevation")

efn_var_height <- with(
  silwood_efn_heights,
  aggregate(Elevation ~ ID, FUN = "var")
)
names(efn_var_height) <- c("ID", "var_25m_elevation")

# Combine into a single data frame, merging by the common ID column
efn_elevation_data <- merge(efn_mean_height, efn_var_height)
```

Now we *could* just assume that the row ID values in the summary being in the same order
as the GIS features in the buffered `sf` data, and use `cbind` to add new attributes:

```{code-cell} r
head(cbind(efn_sites, efn_elevation_data))
```

That might even be correct. In general, though, it is *much safer* to set up explicit
labels and then use `merge` to ensure that two data frames are aligned by those labels:

```{code-cell} r
# Add site labels to elevation summary using the row indices from `extract` and
# then drop the ID column
efn_elevation_data$name <- efn_sites$name[efn_elevation_data$ID]
efn_elevation_data$ID <- NULL

efn_sites <- merge(efn_sites, efn_elevation_data)
head(efn_sites)
```

We can also extract data from categorical rasters:

```{code-cell} r
# Get the values within the 25m buffer for each EFN site,
efn_sites_LCM <- extract(silwood_LCM, efn_sites_25)
# Add explicit site labels using row index from extract
efn_sites_LCM$name <- efn_sites_25$name[efn_sites_LCM$ID]

# Land cover class counts within 25m of each sensor.
efn_table <- xtabs(
  ~ LandCover + name,
  data = efn_sites_LCM,
  drop.unused.levels = TRUE
)
print(efn_table)
```

We can use that data table to assign habitat classifications from the LCM to the fractal
network sites, by finding the most common habitat within each 25m buffer around the
site, breaking ties at random. This is only an approximation - some sites fall clearly
in one habitat and others span several classes.

```{code-cell} r
# Find which land cover class has the largest count for each site. This is the
# row index of the column maximum. For some reason, R only provides a function
# to find the column index of row maximum values, but we can use the transform
# function t() to rotate the matrix first.
class_max_index <- max.col(t(efn_table), ties = 'random')

site_habitats <- data.frame(
  name = colnames(efn_table),
  habitat = rownames(efn_table)[class_max_index]
)
head(site_habitats)
```

```{admonition} Side note
As a side note, the standard way this works is to use the `terra::rasterize` function to
find all of the raster cells where the cell centre falls within a polygon feature, but
you can optionally choose to also include any cells that the cell boundary touches,
using the `touches=TRUE` setting. The plot below shows the two alternatives for a single
site.
```

```{code-cell} r
:tags: [hide-input]
# Create an extent around a single site
site_111 <- efn_sites_25[1, ]
zoom_to_site_one <- ext(site_111)

# Rasterize using the two methods
cell_touches_false <- rasterize(site_111, silwood_dtm)
cell_touches_true <- rasterize(site_111, silwood_dtm, touches = TRUE)

# Plot side by side as DTM overplotted with rasterized polygon and polygon border
par(mfrow = c(1, 2))

plot(
  silwood_dtm,
  ext = zoom_to_site_one,
  legend = FALSE,
  col = gray.colors(20),
  main = "touches=FALSE"
)
plot(cell_touches_false, add = TRUE, legend = FALSE, col = "firebrick")
plot(st_geometry(site_111), col = NA, add = TRUE)

plot(
  silwood_dtm,
  ext = zoom_to_site_one,
  legend = FALSE,
  col = gray.colors(20),
  main = "touches=TRUE"
)
plot(cell_touches_true, add = TRUE, legend = FALSE, col = "firebrick")
plot(st_geometry(site_111), col = NA, add = TRUE)
```

### Merging rasters and zonal statistics

You can also sample from a raster dataset using another raster dataset. In practice,
this is what is happening when you extract data from a vector feature - the different
features get converted into raster layers in order to identify which cells to extract.

There are two useful approaches here. First, if you want to look at the distribution of
values from one raster with values in another then - as long as the two rasters have the
same projection and resolution - you can combine them into a single raster with multiple
layers:

```{code-cell} r
# Combine the Land Cover and EVI data
LCM_with_EVI <- c(silwood_LCM["LandCover"], evi_silwood)
LCM_with_EVI
```

We can then convert that raster into a data frame containing the cell-by-cell data for
the two layers:

```{code-cell} r
# Get a dataframe of LCM and EVI values, dropping the unused
# land cover classifications
LCM_EVI_df <- droplevels(values(LCM_with_EVI, dataframe = TRUE))
```

We can then visualise the range of EVI values by land cover class:

```{code-cell} r
par(mar = c(4, 12, 1, 1))
plot(
  EVI ~ LandCover,
  data = LCM_EVI_df,
  horizontal = TRUE,
  las = 1,
  xlab = "",
  lab = "EVI"
)
```

If you only want a summary statistic for the values of one raster within the classes of
another categorical raster, use the `terra::zonal` function to extract so-called 'zonal
statistics' for each raster category.

```{code-cell} r
# Extract the median EVI values for each LCM class
zonal(evi_silwood, silwood_LCM[["LandCover"]], fun = "median")
```

## Image classification

We already have the CEH Land Cover map, but we may be able to get a better local model
of land cover by classifying the Sentinel 2 data. Image classification is the process of
taking spectral data from an image and identifying particular spectral signatures
(combinations of values in the different bands) with a land cover category. You *can*
classify simple RGB images, but it is often better to use data with more spectral bands:
as we saw with the false colour infrared image, some bands are great at picking out
particular features.

### Unsupervised classification

Unsupervised classification tries to extract clusters of spectral signatures from the
data. There are many approaches, but the basic aim of the algorithms is to try and find
sets of points in the image that have similar spectral signatures.

Here we will use the base R `stats::kmeans` function to carry out k-means clustering on
the data. The `k` of the k-means is the number of clusters we want to identify, and here
we are letting the algorithm pick 10 random starting points from with the image spectra
and then iterating to try and find stable sets of clusters. It then repeats that process
with different starting choices and returns a classification across all of the runs.

```{code-cell} r
# We need to convert the raster data into a data frame giving the
# spectral signature of each cell
values <- as.data.frame(s2_silwood_10m)
head(values)
```

```{code-cell} r
# Now we can run the clustering
n_cats <- 6
s2_kmeans <- kmeans(
  values,
  centers = n_cats,
  iter.max = 500,
  nstart = 5,
  algorithm = "Lloyd"
)

# We can now take the cluster attribute from the output and put those values
# back into a 10m resolution raster
s2_kmeans_map <- rast(s2_silwood_10m, nlyr = 1)
values(s2_kmeans_map) <- s2_kmeans$cluster
```

Now that we have the map, we can add labels and category names, as we did above for the
CEH dataset.

```{code-cell} r
labels <- data.frame(ID = 1:n_cats, category = paste0("Category_", 1:n_cats))
#colours <- data.frame(ID=1:n_cats, colours=hcl.colors(n_cats, "Dark 2"))

colours <- data.frame(ID = 1:n_cats, colours = carto_pal(n_cats, "Safe"))

levels(s2_kmeans_map) <- labels
coltab(s2_kmeans_map) <- colours

plot(s2_kmeans_map)
```

### Supervised classification

The classes from an unsupervised classification are a purely statistical construction:
they often do identify meaningful land cover types, but they need to be interpreted and
it is common to re-run the process with different numbers of classes, or to merge
classes that identify very similar regions.

The alternative of supervised classification avoids that by starting with a training
dataset of sites with known categories. The spectral signatures of those sites can then
be used to assign other sites to classes based on their similarity to the training data.
This does mean that you need to put together a training dataset in one of two ways:

* physically exploring the location with a GPS and assigning classes based on field data
  ("ground truthing"), or
* selecting points from the imagery that visually belong to a particular class
  ("digitization").

Here we use a training set drawn from inspecting the imagery, saved as a set of X and Y
point coordinates and the land cover category at that point. There are multiple sites
for each class, giving a distribution of signatures associated with each class.

```{code-cell} r
# Load the classification data and convert it to an SF point dataset
training_sites <- read.csv("../data/spatial_methods/S2_classification_data.csv")
training_sites <- st_as_sf(
  training_sites,
  coords = c("x", "y"),
  crs = "EPSG:27700"
)

# Plot the data over the top of an aerial image. This is a bit of a hack
# as it plots the vector data first to get the legend, then plots the aerial
# photo over the top and then the training sites _again_.
plot(training_sites, reset = FALSE)
plotRGB(silwood_aerial, add = TRUE)
plot(training_sites, add = TRUE)

# Show a table of the number of training sites for each category.
table(training_sites$category)
```

We can then extract the spectral signatures at each of those sites to give a spectral
training dataset to use in classification.

```{code-cell} r
# Extract a data frame of band values at each training site and add the
# category field to the dataset.
training_spectra <- extract(s2_silwood_10m, training_sites, ID = FALSE)
training_spectra$category <- training_sites$category
```

We will use a regression tree model using the `rpart::rpart` function to assign spectral
signatures to classes. A regression tree finds critical values in the different bands
that separate different classes and provides a simple decision tree based on the
training data that can then be used to classify the whole image.

```{code-cell} r
# Fit a regression tree of the land cover category as a function of the bands
s2_class_model <- rpart(
  category ~ B + G + R + NIR + RE5 + RE6 + RE7 + NNIR + SWIR1 + SWIR2,
  data = training_spectra,
  method = 'class',
  minsplit = 5
)

# Show the regression tree.
print(s2_class_model)
```

The model can then be used to predict values for all of the pixels. The resulting raster
has one layer for each land cover type that gives the probability that the pixel is in
that class.

```{code-cell} r
# Generate the predictions for the whole map
s2_class_probability <- predict(s2_silwood_10m, s2_class_model)

# Plot 3 of the probability layers
plot(s2_class_probability[[1:3]], nc = 3)
```

We can convert it into a land cover map by assigning each pixel to the class where it
has the highest probability.

```{code-cell} r
# Find the layer with the highest probability. The index of that code gives the
# associated land  cover type
s2_class_map <- which.max(s2_class_probability)

# Assign level labels to the index codes.
levels(s2_class_map) <- data.frame(
  id = 1:7,
  class = names(s2_class_probability)
)
plot(s2_class_map, col = carto_pal(7, "Safe"))
```

It is good practice to partition your training dataset to then test the accuracy of the
classification - can your model successfully predict the classes of the data retained in
the test partition. There are a lot of approaches to this (k-fold cross validation is a
common one) but these are outside the scope of this practical.

:::{tip} Generating training data
:class: dropdown

Digitizing training data is one of those tasks where it may be easier to use a dedicated
GIS program like GIS. This is mostly because it is easier to zoom in on an image to
precisely place the training locations.

However, you can use R to create training datasets. The code below defines a function
that can be used to generate a training data frame and then extend it with training data
for different classes.

```{code-block} r
pick_training_sites <- function(category, df = NULL) {
  #' Function to add training data locations by clicking on a displayed map.
  #'
  #' The function returns a data frame with the X and Y coordinates of the clicked
  #' points and a category field giving the `category` label for with the points.
  #' Press 'Escape' to finish collecting points and return a dataframe of coordinates.
  #' The returned dataframe for one category can be passed back into the `df`
  #' argument to append sites for a new category to the existing data.

  # Pick the points from a plotted GIS map
  xy <- draw("points", pch = 4)
  # Convert the selected coordinates to a dataframe and add the category label
  new_data <- as.data.frame(crds(xy))
  new_data$category <- category

  # Return the new_data appended to any existing data
  return(rbind(df, new_data))
}

# Plot the image
plotRGB(silwood_aerial)

# Build up the training set by clicking on the image and then pressing
# "escape" to finish defining one class and to move onto the next category
df <- pick_training_sites("Urban")
df <- pick_training_sites("Grassland", df = df)
df <- pick_training_sites("Water", df = df)
df <- pick_training_sites("Silwood Lake", df = df)
df <- pick_training_sites("Bare Ground", df = df)
df <- pick_training_sites("Woodland", df = df)
df <- pick_training_sites("Road", df = df)

# Export the data
write.csv(
  df,
  "../data/spatial_methods/S2_classification_data.csv",
  row.names = FALSE
)
```
:::

## Saving GIS files

```{code-cell} r
:tags: [remove-cell]
# Remove any existing data output folder rather than have to stick a load of
# overwrite=TRUE arguments in the student facing text.
if (dir.exists("outputs")) {
  unlink("outputs", recursive = TRUE)
}
```

We have created a lot of new dataset during this practical, which we should save for
future use. The first thing to do is create a new directory to save the data files in:

```{code-cell} r
# Create an output directory
dir.create("outputs")
setwd("outputs")
```

### Saving raster data

We can write raster data out using the `terra::writeRaster` function. This function
writes all the bands in the dataset out to a single file. The function uses the file
suffix of the file name you provide to set the output format: there are lots of formats,
but GeoTIFF is widely used and a good general choice.

```{code-cell} r
# Save the NDVI and EVI data
writeRaster(ndvi_silwood, "NDVI_Silwood.tiff")
writeRaster(evi_silwood, "EVI_Silwood.tiff")

# Save the multiband Sentinel 2 data
writeRaster(s2_silwood_10m, "Sentinel2_Silwood.tiff")
```

### Saving vector data

The `sf_st::write` function is used to write vector data to file. Again, the file format
is inferred from the output file name. This `sf_st::write` function is slightly more
complex because file formats work in slightly different ways. The function has three
main arguments:

* `obj`: The `sf` object you want to write to a file.
* `dsn`: The *data source name* that usually gives a filename that the data will be
  written to.
* `layer`: A *layer name* within the data source that the data will be saved under. Not
  all formats support multiple layers (e.g. shapefiles), so you do not always need to
  provide a layer name.

There are many, *many* vector file formats - see the help file on `sf::st_drivers()` and
the output

```{code-cell} r
st_drivers()$name
```

The GeoPackage format is generally more convenient because it is a single file and can
hold multiple layers. The code below saves the processed VML subsets to a single
GeoPackage file.

```{code-cell} r
# Save the VML to GPKG
st_write(
  silwood_VML_roads,
  dsn = "OS_VML_Silwood_NHM.gpkg",
  layer = "silwood_VML_roads"
)
st_write(
  silwood_VML_water,
  dsn = "OS_VML_Silwood_NHM.gpkg",
  layer = "silwood_VML_water"
)
```

Although the Shapefile format is more widely known, the inconvience of having multiple
files is high and often leads to problems with incomplete datasets. It also has some odd
constraints - as you can see in the output below, there is a limit to the length of
attribute table field names in shapefiles. Other formats are better but may be less
familiar to other users.

```{code-cell} r
# Save the sensors as shapefile
st_write(efn_sites, dsn = "efn_sites.shp")
```

We will also save our fractal network sites as BNG coordinates along with the LCM
habitat type data, and also use this to demonstrate exporting point data back into a CSV
file.

```{code-cell} r
# Merge habitat data to sf object using site name
efn_sites <- merge(efn_sites, site_habitats)

st_write(
  efn_sites,
  "Silwood_EFN_sites_habitat.csv",
  layer_options = "GEOMETRY=AS_XY"
)
```
