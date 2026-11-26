# Build notes
Use Debian 12 amd64 as the build host. Install live-build, debootstrap,
xorriso and squashfs-tools. The live-build `config/` directory copies
`config/includes.chroot/` into the live filesystem. First builds need network
access and significant disk space. If a build fails, check DNS/package
repository access, run `sudo lb clean --purge`, then retry.
