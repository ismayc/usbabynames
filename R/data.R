#' @importFrom tibble tibble
NULL

#' Baby names
#'
#' Full baby name data provided by the SSA, for births from 1880 to 2025.
#' Includes every name with at least 5 uses for a sex in a year.
#'
#' SSA revises earlier years in each release, so counts before 2018 can differ
#' a little from those in the original babynames package.
#'
#' @format A data frame with five variables:
#' \describe{
#' \item{\code{year}}{Year of birth}
#' \item{\code{sex}}{Sex, \code{"F"} or \code{"M"}}
#' \item{\code{name}}{Name}
#' \item{\code{n}}{Number of uses}
#' \item{\code{prop}}{\code{n} divided by the total number of applicants of
#'   that sex born in that year (see \code{\link{applicants}})}
#' }
#' @source \url{https://www.ssa.gov/oact/babynames/limits.html}, tabulated by
#'   SSA from its records as of March 1, 2026.
#' @examples
#' subset(babynames, year == 2025 & n > 12000)
"babynames"

#' Applicants
#'
#' Number of applicants for a Social Security card, by year of birth and sex.
#' SSA cards were first issued in 1936, but were only needed for people with
#' an income. In 1986, the law changed, effectively requiring all children to
#' get a Social Security number at birth. Totals for early birth years
#' therefore cover only part of the births in those years.
#'
#' @format A data frame with three variables: \code{year}, \code{sex}, and
#'   \code{n_all} (the number of applicants).
#' @source \url{https://www.ssa.gov/oact/babynames/numberUSbirths.html}
#' @examples
#' tail(applicants)
"applicants"

#' Life tables
#'
#' Cohort life tables from the SSA for each birth year from 1900 to 2025.
#' Deaths after 2023 are projections: these are the intermediate
#' (Alternative II) assumptions of the 2026 Trustees Report.
#'
#' The original babynames package held only every tenth birth year, from an
#' older projection, so its values differ from these.
#'
#' @format A data frame with nine variables:
#' \describe{
#' \item{\code{x}}{Age in years}
#' \item{\code{qx}}{Probability of death at age \code{x}}
#' \item{\code{lx}}{Number of survivors, of a birth cohort of 100,000, at
#'   exact age \code{x}}
#' \item{\code{dx}}{Number of deaths between ages \code{x} and \code{x + 1}}
#' \item{\code{Lx}}{Number of person-years lived between ages \code{x} and
#'   \code{x + 1}}
#' \item{\code{Tx}}{Total number of person-years lived beyond age \code{x}}
#' \item{\code{ex}}{Average number of years of life remaining for members of
#'   the cohort alive at age \code{x}}
#' \item{\code{sex}}{Sex, a factor with levels \code{M} and \code{F}}
#' \item{\code{year}}{Year of birth}
#' }
#' @source \url{https://www.ssa.gov/OACT/Downloadables/CY/index.html}
#' @examples
#' subset(lifetables, year == 1990 & x == 0)
"lifetables"

#' Births
#'
#' Live births in the United States, 1909 to 2025.
#'
#' @format A data frame with two variables: \code{year} and \code{births}, the
#'   number of live births (rounded to the nearest 1000 up to 2001).
#' @source 1909 to 2009: the original babynames package, from the US Census
#'   Bureau and the National Center for Health Statistics (NCHS). 2010 to 2024:
#'   NCHS, \emph{Births: Final Data for 2024}, Table 1,
#'   \url{https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-02.pdf}. 2025: NCHS
#'   Data Brief 571, \url{https://www.cdc.gov/nchs/products/databriefs/db571.htm}.
#' @examples
#' tail(births)
"births"
