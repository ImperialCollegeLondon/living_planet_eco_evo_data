---
authors:
  - name: Jacob Cook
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
short_title: Metadata quality
---

# Metadata quality practical

In recent years it has become increasingly common for journals to expect the data used
for an analysis to be made available when a paper is published, provided that there
isn’t a strong reason for confidentiality (e.g. data describing the ranges of animals
threatened by hunting). This is so that the analyses can be reproduced, and to
facilitate future (meta) analyses of the data. However, the metadata of these datasets
often leave a lot to be desired, making many analyses far less reproducible than they
should be.

The tasks in this practical session are intended to help you understand the importance
of producing datasets with good quality metadata. This requires critically assessing
published datasets, and using this to inform how you structure the metadata of your own
datasets.

## Task 1: Evaluation of metadata of published datasets (~25 minutes)

The single most important criteria to assess metadata by is whether or not you can
understand what the data contains in the dataset is and how it was produced. Beyond
this, there are more detailed criteria that you should also think about when assessing
the datasets.

  | Criteria                       | Description                                                                                                                                                                      |
  | ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
  | Data access conditions         | Are the conditions for using the data included?                                                                                                                                  |
  | Authors                        | Are the authors of the data named (preferably included institutional affiliations, contact details, ORCID)?                                                                      |
  | Overall description            | Is the overall content of the dataset described somewhere                                                                                                                        |
  | Sheet/file description         | Does each file/sheet have an individual description                                                                                                                              |
  | Keywords                       | Are keywords provided (these are used to make the dataset more easily discoverable)?                                                                                             |
  | Publication information        | These datasets are associated with a publication, is there anything in the dataset that allows you to find it?                                                                   |
  | Funding and Permit information | Research always has to be funded by someone and generally has to be approved by someone (e.g. a permit authority), is this information included in the dataset?                  |
  | Geographic information         | Is each location that data was taken from specified?                                                                                                                             |
  | Temporal information           | Is the timing of each observation recorded (this can be a time window if appropriate)?                                                                                           |
  | Taxonomic information          | Are taxonomic observations unambiguous, i.e. are gannet vs mulberry confusions ruled out. Are links made to recognised taxonomic authorities (e.g. GBIF)?                        |
  | Data description               | For each column/row of data is a name and description of the type of data it is provided?                                                                                        |
  | Units                          | Does each data row/column have units specified (where appropriate)                                                                                                               |
  | Category descriptions          | Where categorial data is used, are all possible categorisations stated? Are all categories clearly described? (Ignore cases where the categories are binary, e.g. True vs False) |
  | Method description             | Does each data row/column have a method description which is clear and comprehensive? Is there enough information given to repeat the data collection?                           |
  | Data gatherers                 | Is it clear who was involved in gathered each part of the data?                                                                                                                  |
  | Repetition of information      | Is any information in the categories provided more times than it’s needed?                                                                                                       |

The table above is by no means an exhaustive list. So, if you there's anything else you
feel is missing from the metadata please do record that.

% TODO - THE LINK BELOW WILL NEED TO BE UPDATED FOR SUBSEQUENT YEARS
Below, there links to 10 datasets taken from real published papers. In your groups you
should divide the datasets between you and critique them. I would recommend working in
pairs for this, but you are welcome to divide the datasets as you see fit. You should
add your feedback into [this
survey](https://canvas.imperial.ac.uk/courses/10059/assignments/314522/) on the Canvas
page.

  | Dataset name                                                                                                         | DOI (link)                                                         |
  | -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
  | Tree census data from the SAFE Project 2011–2020                                                                     | [10.5281/zenodo.14882505](https://doi.org/10.5281/zenodo.14882506) |
  | MLA-01 vertical and diurnal stem respiration campaign                                                                | [10.5281/zenodo.14408901](https://doi.org/10.5281/zenodo.14408901) |
  | Soil microbial communities from tropical forest and oil palm                                                         | [10.5281/zenodo.13341607](https://doi.org/10.5281/zenodo.13341607) |
  | Mycelial soil fungal community attributes and mycelial production across a forest disturbance gradient               | [10.5281/zenodo.13122106](https://doi.org/10.5281/zenodo.13122106) |
  | Stem respiration in SAFE intensive GEM carbon plots                                                                  | [10.5281/zenodo.12799888](https://doi.org/10.5281/zenodo.12799888) |
  | Forest microclimate data from 2nd order sites                                                                        | [10.5281/zenodo.1441584](https://doi.org/10.5281/zenodo.1441584)   |
  | Functional trait data for taxa recorded at SAFE                                                                      | [10.5281/zenodo.7789415](https://doi.org/10.5281/zenodo.7789415)   |
  | Assessment of acoustic indices for monitoring phylogenetic and temporal patterns of biodiversity in tropical forests | [10.5281/zenodo.7740619](https://doi.org/10.5281/zenodo.7740619)   |
  | Benign effects of logging on aerial insectivorous bats in Southeast Asia revealed by remote sensing technologies     | [10.5281/zenodo.7740420](https://doi.org/10.5281/zenodo.7740420)   |
  | Downsized camera trap images for automated classification                                                            | [10.5281/zenodo.6627706](https://doi.org/10.5281/zenodo.6627706)   |

## Task 2: Adding deployment metadata to existing datasets (~1.5 hours)

One of the most important things to achieve with a metadata format is a consistent
standard, as this makes the life of anyone doing meta-analysis/reanalysis much easier as
all data following the standard can be read in and analysed in the same way. We are
looking to ensure that all data gathered as part of Silwood Park teaching is recorded
following the same standard.

The camera trap, microclimate and acoustic datasets that you have gathered so have been
formatted for you following the [SAFE data
format](https://safedata-validator.readthedocs.io/en/stable/data_providers/data_format/overview.html),
which is an ecological metadata format designed to be consistent with the [FAIR data
principles](https://pmc.ncbi.nlm.nih.gov/articles/PMC4792175/). What is missing from
these datasets are details of the sensor deployments (which you recorded on epicollect).
You should divide the datasets between your group, and add the details of each
deployment in. It needs to be clear which deployment each recorded measurement is linked
to.

When adding the deployment details, keep in mind the criteria used in the previous task,
particularly that you need to ensure that enough information is included that a complete
stranger would understand what you did. You may need to add additional worksheets to the
datasets. However, when doing so make sure to bear in mind readability and avoiding
unnecessary repetition of information.

Once you group is happy with your datasets please upload them to the course OneDrive and
let one of the GTAs know. We will validate the dataset using the `safedata_validator`
and send you a report of things that need to be fixed with the dataset.
