To publish:

```
sh bin/publish.sh
```

This stamps every stylesheet link with a hash of the CSS (`css/site.css?v=abc12345`)
so returning visitors never load a stale cached stylesheet, then rsyncs the site to
`taylorar@distantviewing.org:/home/taylorar/public_html/distantviewing`, leaving out
the git metadata, `bin/`, and the mosaic side files.

`sh bin/publish.sh --stamp` updates the links without syncing.

To rebuild the homepage mosaic, see `bin/hero_mosaic.py`.
