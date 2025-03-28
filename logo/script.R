library(png)


d <- dir("input")
for (i in seq_along(d)) {
  x <- readPNG(file.path("input", d[i]))
  x <- x[seq(65, 900), seq(140, 870),]
  y <- (x[,,1] + x[,,2] + x[,,3]) / 3
  x[,,1] <- y
  x[,,2] <- y
  x[,,3] <- y
  writePNG(x, file.path("bw", d[i]))  
}



