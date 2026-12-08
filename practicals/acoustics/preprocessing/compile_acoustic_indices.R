library(stringr)
library(dplyr)
library(yaml)

# Extract the per-site and per-index outputs from the zip file
hpc_outputs <- "../../data/Acoustics/acoustic_indices_from_hpc.zip"
files <- unzip(zipfile = hpc_outputs, exdir = ".")

# Split by index
aci_files <- sort(files[grepl(pattern = "ACI.csv", files)])
bi_files <- sort(files[grepl(pattern = "BI.csv", files)])
ndsi_files <- sort(files[grepl(pattern = "NDSI.csv", files)])

# Define the constant columns to extract and drop
const <- c(
  "SAMPLINGRATE",
  "BIT",
  "CHANNELS",
  "FFT_W",
  "MIN_FREQ",
  "MAX_FREQ"
)
aci_const <- c(const, "J")
ndsi_const <- c(const[1:4], "ANTHRO_MIN", "ANTHRO_MAX", "BIO_MIN", "BIO_MAX")

# Load the site files for each index into a list
aci_data <- lapply(aci_files, FUN = read.csv)
bi_data <- lapply(bi_files, FUN = read.csv)
ndsi_data <- lapply(ndsi_files, FUN = read.csv)

# Get a list of sites and get counts of values by site
sites <- str_extract(
  string = names(aci_data),
  pattern = "([A-Z0-9]+)_ACI.csv",
  group = 1
)

# Check counts of sites
data.frame(
  sites = sites,
  aci = sapply(aci_data, FUN = nrow),
  bi = sapply(bi_data, FUN = nrow),
  ndsi = sapply(ndsi_data, FUN = nrow)
)

# Add the site name into each ACI data frame - after we merge the indices into a single
# file this site labels all indices.
aci_data <- mapply(
  FUN = function(X, Y) {
    X$site <- Y
    return(X)
  },
  aci_data,
  sites,
  SIMPLIFY = FALSE
)

# Combine lists into a single dataframe per index
aci_data <- do.call(what = rbind, args = aci_data)
bi_data <- do.call(what = rbind, args = bi_data)
ndsi_data <- do.call(what = rbind, args = ndsi_data)

# Extract the constant values from the first row and write to a YAML file
aci_details <- as.list(aci_data[1, aci_const])
bi_details <- as.list(bi_data[1, const])
ndsi_details <- as.list(ndsi_data[1, ndsi_const])

write_yaml(
  list(ACI = aci_details, BI = bi_details, NDSI = ndsi_details),
  file = "../../data/Acoustics/acoustic_index_setting.yaml"
)

# Reduce data frames to required columns
aci_data <- aci_data |>
  rename(ACI = LEFT_CHANNEL) |>
  select(all_of(c("FILENAME", "DURATION", "ACI", "site")))

bi_data <- bi_data |>
  rename(BI = LEFT_CHANNEL) |>
  select(all_of(c("FILENAME", "BI")))

ndsi_data <- ndsi_data |>
  rename(NDSI = LEFT_CHANNEL) |>
  select(all_of(c("FILENAME", "NDSI")))

# Combine on common FILENAME field
data <- merge(merge(aci_data, bi_data), ndsi_data)

# Add a timestamp from the filename
timestring <- str_extract(
  string = data$FILENAME,
  pattern = "([0-9]{8}_[0-9]{6}).wav",
  group = 1
)
data$timestamp <- as.POSIXct(timestring, format = "%Y%m%d_%H%M%S")

# Export the data
write.csv(data, "../../data/Acoustics/acoustic_indices.csv", row.names = FALSE)

# Tidy up extracted files
file.remove(files)
