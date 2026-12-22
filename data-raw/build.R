# Builds every dataset in the package from the committed files in
# data-raw/source/. Run from the package root: Rscript data-raw/build.R
# See data-raw/README.md for the origin of each source file.

suppressPackageStartupMessages({
  library(dplyr)
  library(readr)
})

src <- function(x) file.path("data-raw", "source", x)
last_year <- 2025L

# applicants ---------------------------------------------------------------
raw <- read_csv(src("ssa-applicants-2026.csv"), col_types = "iiii")
stopifnot(raw$M + raw$F == raw$total, raw$year == 1880:last_year)

applicants <- bind_rows(
  tibble(year = raw$year, sex = "F", n_all = raw$F),
  tibble(year = raw$year, sex = "M", n_all = raw$M)
) |>
  arrange(year, sex)

# babynames ----------------------------------------------------------------
exdir <- tempfile("names")
unzip(src("ssa-names-2026-05-08.zip"), exdir = exdir)
files <- file.path(exdir, sprintf("yob%d.txt", 1880:last_year))
stopifnot(file.exists(files))

# na = "" keeps any child named "Na" or "NA" as text.
read_year <- function(path) {
  read_csv(path, col_names = c("name", "sex", "n"), col_types = "cci", na = "")
}

babynames <- lapply(files, read_year) |>
  setNames(1880:last_year) |>
  bind_rows(.id = "year") |>
  # year is a double, as in the original babynames package
  mutate(year = as.numeric(year)) |>
  # ties on n keep SSA's alphabetical order, because arrange() is stable
  arrange(year, sex, desc(n)) |>
  left_join(applicants, by = c("year", "sex")) |>
  # 8 decimals is what zapsmall() gave in the original package
  mutate(prop = round(n / n_all, 8)) |>
  select(year, sex, name, n, prop)

# lifetables ---------------------------------------------------------------
read_life <- function(sex) {
  path <- src(sprintf("CohLifeTables_%s_Alt2_TR2026.csv", sex))
  label <- c(M = "Males", F = "Females")[[sex]]
  stopifnot(trimws(read_lines(path, skip = 2, n_max = 1)) == label)
  read_csv(
    path,
    skip = 6,
    col_names = c("year", "x", "qx", "lx", "dx", "Lx", "Tx", "ex",
                  "Dx", "Mx", "Ax", "Nx", "ax", "ax12"),
    col_types = strrep("d", 14)
  ) |>
    mutate(sex = factor(sex, levels = c("M", "F")))
}

lifetables <- bind_rows(read_life("M"), read_life("F")) |>
  filter(year <= last_year) |>
  arrange(year, sex, x) |>
  select(x, qx, lx, dx, Lx, Tx, ex, sex, year)

# births -------------------------------------------------------------------
births <- read_csv(src("births.csv"), col_types = "ii")

# save ---------------------------------------------------------------------
plain <- function(d) {
  attr(d, "spec") <- NULL
  attr(d, "problems") <- NULL
  as_tibble(as.data.frame(d))
}
applicants <- plain(applicants)
babynames <- plain(babynames)
lifetables <- plain(lifetables)
births <- plain(births)

dir.create("data", showWarnings = FALSE)
for (d in c("applicants", "babynames", "lifetables", "births")) {
  save(list = d, file = file.path("data", paste0(d, ".rda")),
       compress = "xz", version = 2)
  cat(d, nrow(get(d)), "rows\n")
}
