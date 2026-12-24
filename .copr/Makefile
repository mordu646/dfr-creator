# Used by COPR (make_srpm): builds the SRPM from the git checkout.
# COPR calls: make -f .copr/Makefile srpm outdir=... spec=...
top := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
version = $(shell sed -n 's/^Version: *//p' $(top)/dfr-creator.spec)

srpm:
	command -v git >/dev/null || dnf -y install git-core
	git -c safe.directory='*' -C $(top) archive --prefix=dfr-creator-$(version)/ \
		-o $(top)/dfr-creator-$(version).tar.gz HEAD
	rpmbuild -bs $(top)/dfr-creator.spec \
		--define "_sourcedir $(top)" --define "_srcrpmdir $(outdir)"
