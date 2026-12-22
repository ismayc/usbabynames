key <- function(d) paste(d$year, d$sex)

test_that("tables have the columns and types of the original package", {
  expect_s3_class(babynames, "tbl_df")
  expect_identical(
    vapply(babynames, typeof, ""),
    c(year = "double", sex = "character", name = "character",
      n = "integer", prop = "double")
  )
  expect_identical(
    vapply(applicants, typeof, ""),
    c(year = "integer", sex = "character", n_all = "integer")
  )
  expect_identical(vapply(births, typeof, ""),
                   c(year = "integer", births = "integer"))
  expect_named(lifetables,
               c("x", "qx", "lx", "dx", "Lx", "Tx", "ex", "sex", "year"))
  expect_identical(levels(lifetables$sex), c("M", "F"))
})

test_that("every year is present, once", {
  expect_equal(unique(babynames$year), 1880:2025)
  expect_identical(key(applicants),
                   paste(rep(1880:2025, each = 2), c("F", "M")))
  expect_identical(births$year, 1909:2025)
  expect_equal(nrow(lifetables), 126 * 2 * 120)
  expect_false(anyDuplicated(lifetables[c("year", "sex", "x")]) > 0)
  expect_false(anyDuplicated(babynames[c("year", "sex", "name")]) > 0)
})

test_that("row counts and totals match the source files", {
  expect_equal(nrow(babynames), 2181032)
  expect_equal(sum(babynames$n[babynames$year == 2025]), 3315343)
  expect_equal(sum(applicants$n_all[applicants$year == 2025]), 3593747)
})

test_that("known values match SSA and NCHS", {
  top <- babynames[babynames$year == 2025, ]
  expect_equal(top$name[top$sex == "F"][1:3], c("Olivia", "Charlotte", "Emma"))
  expect_equal(top$name[top$sex == "M"][1:3], c("Liam", "Noah", "Oliver"))
  expect_equal(top$n[top$sex == "F"][1], 13544L)
  expect_equal(births$births[births$year %in% c(2017, 2024, 2025)],
               c(3855500L, 3628934L, 3612012L))
  e0 <- lifetables$ex[lifetables$year == 1900 & lifetables$x == 0]
  expect_equal(e0, c(51.51, 58.28), tolerance = 1e-3)
})

test_that("babynames is complete, in range, and sorted", {
  expect_false(anyNA(babynames))
  expect_gte(min(babynames$n), 5L)
  expect_true(all(grepl("^[A-Z][a-z]+$", babynames$name)))
  expect_false(is.unsorted(order(babynames$year, babynames$sex, -babynames$n)))
})

test_that("prop is n over the applicants of that year and sex", {
  n_all <- applicants$n_all[match(key(babynames), key(applicants))]
  expect_lt(max(abs(babynames$prop - babynames$n / n_all)), 1e-8)
})

test_that("names never outnumber applicants", {
  named <- tapply(babynames$n, key(babynames), sum)
  expect_true(all(named[key(applicants)] <= applicants$n_all))
})

test_that("life tables are internally consistent", {
  by_cohort <- split(lifetables, lifetables[c("year", "sex")])
  expect_true(all(vapply(by_cohort, function(d) {
    d$lx[1] == 1e5 && all(d$x == 0:119) && all(diff(d$lx) <= 0) &&
      # survivors fall by the deaths, within rounding
      all(abs(-diff(d$lx) - d$dx[-120]) <= 1)
  }, logical(1))))
  # SSA gives exactly 1 at ages 118 and 119 for birth years 1901 to 1903
  expect_true(all(lifetables$qx > 0 & lifetables$qx <= 1))
})
