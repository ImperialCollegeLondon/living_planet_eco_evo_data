library(stringr)
library(dplyr)
library(yaml)
library(jsonlite)

compile_results <- function(hpc_outputs_zip, file_label) {
  #' Function to compile outputs of HPC birdnet processing into a single results file
  #'
  #' The function is expecting the zipfile to contain the output directory from running
  #' process_birdnet_session using a given model. The directory should contain per site
  #' directories that include:
  #'
  #'   SITENAME_results.csv
  #'   SITENAME_processing.json
  #'
  #' The compilation creates a simple processing summary table of files processed and
  #' skipped and then a single results CSV.

  #' Arguments:
  #'  hpc_outputs_zip: Path to a zipfile containing HPC outputs
  #'  file_label: A string used to label the compiled outputs

  # Extract the zipped processing outputs
  files <- unzip(zipfile = hpc_outputs_zip, exdir = ".")
  outdir <- dirname(hpc_outputs_zip)

  # Generate a summary of the processing reports
  json_processing_files <- str_subset(
    string = files,
    pattern = "_processing.json$"
  )

  processing_data <- list()
  for (processing_file in json_processing_files) {
    processing_data <- c(
      processing_data,
      list(c(
        site = str_extract(
          string = basename(processing_file),
          pattern = "^[^_]+"
        ),
        lengths(fromJSON(processing_file))
      ))
    )
  }

  processing_data <- data.frame(do.call(what = rbind, args = processing_data))
  write.csv(
    processing_data,
    file.path(outdir, sprintf(fmt = "%s_processing_summary.csv", file_label)),
    row.names = FALSE,
    quote = FALSE
  )

  # Compile the CSV files into a single table
  results_files <- str_subset(string = files, pattern = "_results.csv$")

  results <- lapply(results_files, FUN = read.csv)
  results <- do.call(what = rbind, args = results)

  # Export the data
  write.csv(
    results,
    file.path(outdir, sprintf(fmt = "silwood_%s_results.csv", file_label)),
    row.names = FALSE,
    quote = FALSE
  )

  # Tidy up extracted files
  file.remove(files)

  # Invisible null return
  invisible()
}

compile_results(
  hpc_outputs_zip = "../../data/Acoustics/model_3.0.zip",
  file_label = "birdnet_v30"
)


compile_results(
  hpc_outputs_zip = "../../data/Acoustics/model_2.4.zip",
  file_label = "birdnet_v24"
)

compile_results(
  hpc_outputs_zip = "../../data/Acoustics/model_perch.zip",
  file_label = "birdnet_perch"
)
