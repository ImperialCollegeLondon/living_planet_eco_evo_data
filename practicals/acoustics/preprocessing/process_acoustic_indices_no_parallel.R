#' R script to batch process the calculation of acoustic indices from recordings for the
#' EcoEvoDataScience module. The directory structure needs to be structured as:
#'
#'        ── root
#'        │   ├── sites
#'        │   │   ├── site_name
#'        │   │   │   ├── Data
#'        │   │   │   │   ├── 20240802_054502.wav
#'        │   │   │   │   ├── 20240802_055002.wav
#'        │   ...
#'        ── outputs # created as needed
#'        ── script_files etc
#'
#' Each `site_name` directory is basically the contents of the data downloaded from the
#' song meters. The script is then expecting to be run in an array job and will use the
#' array index to pick up one of the site folders and process all the files in the
#' folder.

library(soundecology)
library(tuneR)

# Path handling
root_directory <- "/rds/general/user/dorme/home/acoustics_2026"
output_directory <- file.path(root_directory, "outputs")
if (!dir.exists(output_directory)) {
  dir.create(output_directory)
}

# Get the target site for this subjob
array_job <- as.integer(Sys.getenv("PBS_ARRAY_INDEX"))
sites <- dir(file.path(root_directory, "sites"))
sites <- sort(sites[!grepl(pattern = "*.zip$", sites)])
subjob_site <- sites[array_job]

# Get the path to the WAV file directory for this site
sites_directory <- file.path(root_directory, "sites", subjob_site, "Data")
files <- dir(path = sites_directory, pattern = "*.wav", full.names = TRUE)[1:10]

aci_results <- NULL
bi_results <- NULL
ndsi_results <- NULL

for (file in files) {
  # Try and load the data
  audio <- try(readWave(file))
  if (inherits(audio, what = 'try-error')) {
    print(sprintf(fmt = "Could not read: %s", file))
    next
  }
  print(sprintf(fmt = "Loaded: %s", file))

  data <- list(
    FILENAME = basename(file),
    SAMPLINGRATE = audio@samp.rate,
    BIT = audio@bit,
    DURATION = length(audio@left) / audio@samp.rate,
    CHANNELS = 1 # hard-coded mono
  )

  # Acoustic index
  aci_value <- try(acoustic_complexity(
    soundfile = audio,
    min_freq = 1000,
    max_freq = 11000,
    j = 5,
    fft_w = 512
  ))
  if (inherits(aci_value, what = 'try-error')) {
    aci_data <- list(
      INDEX = "acoustic_complexity",
      FFT_W = NA,
      MIN_FREQ = NA,
      MAX_FREQ = NA,
      J = NA,
      LEFT_CHANNEL = NA,
      RIGHT_CHANNEL = NA
    )
  } else {
    aci_data <- list(
      INDEX = "acoustic_complexity",
      FFT_W = 512,
      MIN_FREQ = 1000,
      MAX_FREQ = 11000,
      J = 5,
      LEFT_CHANNEL = aci_value$AciTotAll_left,
      RIGHT_CHANNEL = aci_value$AciTotAll_right
    )
  }

  aci_results <- c(aci_results, list(as.data.frame(c(data, aci_data))))

  # NDSI
  ndsi_value <- try(ndsi(
    soundfile = audio,
    fft_w = 1024,
    anthro_min = 1000,
    anthro_max = 2000,
    bio_min = 2000,
    bio_max = 11000
  ))
  if (inherits(ndsi_value, what = 'try-error')) {
    ndsi_data <- list(
      INDEX = "ndsi",
      FFT_W = NA,
      ANTHRO_MIN = NA,
      ANTHRO_MAX = NA,
      BIO_MIN = NA,
      BIO_MAX = NA,
      LEFT_CHANNEL = NA,
      RIGHT_CHANNEL = NA
    )
  } else {
    ndsi_data <- list(
      INDEX = "ndsi",
      FFT_W = 1024,
      ANTHRO_MIN = 1000,
      ANTHRO_MAX = 2000,
      BIO_MIN = 2000,
      BIO_MAX = 11000,
      LEFT_CHANNEL = ndsi_value$ndsi_left,
      RIGHT_CHANNEL = ndsi_value$ndsi_right
    )
  }

  ndsi_results <- c(ndsi_results, list(as.data.frame(c(data, ndsi_data))))

  # Bioacoustic index
  bi_value <- try(bioacoustic_index(
    soundfile = audio,
    min_freq = 1000,
    max_freq = 11000,
    fft_w = 512
  ))

  if (inherits(bi_value, what = 'try-error')) {
    bi_data <- list(
      INDEX = "bioacoustic_index",
      FFT_W = NA,
      MIN_FREQ = NA,
      MAX_FREQ = NA,
      LEFT_CHANNEL = NA,
      RIGHT_CHANNEL = NA
    )
  } else {
    bi_data <- list(
      INDEX = "bioacoustic_index",
      FFT_W = 512,
      MIN_FREQ = 1000,
      MAX_FREQ = 11000,
      LEFT_CHANNEL = bi_value$left_area,
      RIGHT_CHANNEL = bi_value$right_area
    )
  }

  bi_results <- c(bi_results, list(as.data.frame(c(data, bi_data))))
}


aci_df <- do.call(what = rbind, args = aci_results)
bi_df <- do.call(what = rbind, args = bi_results)
ndsi_df <- do.call(what = rbind, args = ndsi_results)

write.csv(
  aci_df,
  file = file.path(output_directory, paste0(subjob_site, "_ACI.csv")),
  row.names = FALSE,
  quote = FALSE
)
write.csv(
  bi_df,
  file = file.path(output_directory, paste0(subjob_site, "_BI.csv")),
  row.names = FALSE,
  quote = FALSE
)
write.csv(
  ndsi_df,
  file = file.path(output_directory, paste0(subjob_site, "_NDSI.csv")),
  row.names = FALSE,
  quote = FALSE
)
