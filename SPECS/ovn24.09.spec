# Copyright (C) 2009, 2010, 2013, 2014 Nicira Networks, Inc.
#
# Copying and distribution of this file, with or without modification,
# are permitted in any medium without royalty provided the copyright
# notice and this notice are preserved.  This file is offered as-is,
# without warranty of any kind.
#
# If tests have to be skipped while building, specify the '--without check'
# option. For example:
# rpmbuild -bb --without check rhel/openvswitch-fedora.spec

# This defines the base package name's version.

%define pkgver 2.13
%define pkgname ovn24.09

# If libcap-ng isn't available and there is no need for running OVS
# as regular user, specify the '--without libcapng'
%bcond_without libcapng

# Enable PIE, bz#955181
%global _hardened_build 1

# RHEL-7 doesn't define _rundir macro yet
# Fedora 15 onwards uses /run as _rundir
%if 0%{!?_rundir:1}
%define _rundir /run
%endif

# Build python2 (that provides python) and python3 subpackages on Fedora
# Build only python3 (that provides python) subpackage on RHEL8
# Build only python subpackage on RHEL7
%if 0%{?rhel} > 7 || 0%{?fedora}
# On RHEL8 Sphinx is included in buildroot
%global external_sphinx 1
%else
# Don't use external sphinx (RHV doesn't have optional repositories enabled)
%global external_sphinx 0
%endif

# We would see rpmlinit error - E: hardcoded-library-path in '% {_prefix}/lib'.
# But there is no solution to fix this. Using {_lib} macro will solve the
# rpmlink error, but will install the files in /usr/lib64/.
# OVN pacemaker ocf script file is copied in /usr/lib/ocf/resource.d/ovn/
# and we are not sure if pacemaker looks into this path to find the
# OVN resource agent script.
%global ovnlibdir %{_prefix}/lib

Name: %{pkgname}
Summary: Open Virtual Network support
Group: System Environment/Daemons
URL: http://www.ovn.org/
Version: 24.09.2
Release: 74%{?commit0:.%{date}git%{shortcommit0}}%{?dist}
Provides: openvswitch%{pkgver}-ovn-common = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes: openvswitch%{pkgver}-ovn-common < 2.11.0-1

# Nearly all of openvswitch is ASL 2.0.  The bugtool is LGPLv2+, and the
# lib/sflow*.[ch] files are SISSL
License: ASL 2.0 and LGPLv2+ and SISSL

%define ovncommit df4f80a60d4cd712870aa73d32d5677448c11c78

# Always pull an upstream release, since this is what we rebase to.
Source: https://github.com/ovn-org/ovn/archive/%{ovncommit}.tar.gz#/ovn-%{version}.tar.gz

%define ovscommit 9101ec5163232ec120c00333fd977393f87582d1
%define ovsshortcommit 9101ec5

Source10: https://github.com/openvswitch/ovs/archive/%{ovscommit}.tar.gz#/openvswitch-%{ovsshortcommit}.tar.gz
%define ovsdir ovs-%{ovscommit}

%define docutilsver 0.12
%define pygmentsver 1.4
%define sphinxver   1.1.3
Source100: https://pypi.io/packages/source/d/docutils/docutils-%{docutilsver}.tar.gz
Source101: https://pypi.io/packages/source/P/Pygments/Pygments-%{pygmentsver}.tar.gz
Source102: https://pypi.io/packages/source/S/Sphinx/Sphinx-%{sphinxver}.tar.gz

Source500: configlib.sh
Source501: gen_config_group.sh
Source502: set_config.sh

# Important: source503 is used as the actual copy file
# @TODO: this causes a warning - fix it?
Source504: arm64-armv8a-linuxapp-gcc-config
Source505: ppc_64-power8-linuxapp-gcc-config
Source506: x86_64-native-linuxapp-gcc-config

Patch:     %{pkgname}.patch

# FIXME Sphinx is used to generate some manpages, unfortunately, on RHEL, it's
# in the -optional repository and so we can't require it directly since RHV
# doesn't have the -optional repository enabled and so TPS fails
%if %{external_sphinx}
BuildRequires: python3-sphinx
%else
# Sphinx dependencies
BuildRequires: python-devel
BuildRequires: python-setuptools
#BuildRequires: python2-docutils
BuildRequires: python-jinja2
BuildRequires: python-nose
#BuildRequires: python2-pygments
# docutils dependencies
BuildRequires: python-imaging
# pygments dependencies
BuildRequires: python-nose
%endif

BuildRequires: gcc gcc-c++ make
BuildRequires: autoconf automake libtool
BuildRequires: systemd-units openssl openssl-devel
BuildRequires: python3-devel python3-setuptools
BuildRequires: desktop-file-utils
BuildRequires: groff-base graphviz
BuildRequires: unbound-devel

# make check dependencies
BuildRequires: procps-ng
%if 0%{?rhel} == 8 || 0%{?fedora}
BuildRequires: python3-pyOpenSSL
%endif
BuildRequires: tcpdump

%if %{with libcapng}
BuildRequires: libcap-ng libcap-ng-devel
%endif

%if 0%{?rhel} >= 9
BuildRequires: python3-scapy
%endif

Requires: hostname openssl iproute module-init-tools

Requires(post): systemd-units
Requires(preun): systemd-units
Requires(postun): systemd-units

# to skip running checks, pass --without check
%bcond_without check

%description
OVN, the Open Virtual Network, is a system to support virtual network
abstraction.  OVN complements the existing capabilities of OVS to add
native support for virtual network abstractions, such as virtual L2 and L3
overlays and security groups.

%package central
Summary: Open Virtual Network support
License: ASL 2.0
Requires: %{pkgname}
Requires: firewalld-filesystem
Provides: openvswitch%{pkgver}-ovn-central = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes: openvswitch%{pkgver}-ovn-central < 2.11.0-1

%description central
OVN DB servers and ovn-northd running on a central node.

%package host
Summary: Open Virtual Network support
License: ASL 2.0
Requires: %{pkgname}
Requires: firewalld-filesystem
Provides: openvswitch%{pkgver}-ovn-host = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes: openvswitch%{pkgver}-ovn-host < 2.11.0-1

%description host
OVN controller running on each host.

%package vtep
Summary: Open Virtual Network support
License: ASL 2.0
Requires: %{pkgname}
Provides: openvswitch%{pkgver}-ovn-vtep = %{?epoch:%{epoch}:}%{version}-%{release}
Obsoletes: openvswitch%{pkgver}-ovn-vtep < 2.11.0-1

%description vtep
OVN vtep controller

%prep
%autosetup -n ovn-%{ovncommit} -a 10 -p 1

%build
%if 0%{?commit0:1}
# fix the snapshot unreleased version to be the released one.
sed -i.old -e "s/^AC_INIT(openvswitch,.*,/AC_INIT(openvswitch, %{version},/" configure.ac
%endif
./boot.sh

# OVN source code is now separate.
# Build openvswitch first.
# XXX Current openvswitch2.13 doesn't
# use "2.13.0" for version. It's a commit hash
pushd %{ovsdir}
./boot.sh
%configure \
%if %{with libcapng}
        --enable-libcapng \
%else
        --disable-libcapng \
%endif
        --enable-ssl \
        --with-pkidir=%{_sharedstatedir}/openvswitch/pki

make %{?_smp_mflags}
popd

# Build OVN.
# XXX OVS version needs to be updated when ovs2.13 is updated.
%configure \
        --with-ovs-source=$PWD/%{ovsdir} \
%if %{with libcapng}
        --enable-libcapng \
%else
        --disable-libcapng \
%endif
        --enable-ssl \
        --with-pkidir=%{_sharedstatedir}/openvswitch/pki

make %{?_smp_mflags}

%install
%make_install
install -p -D -m 0644 \
        rhel/usr_share_ovn_scripts_systemd_sysconfig.template \
        $RPM_BUILD_ROOT/%{_sysconfdir}/sysconfig/ovn

for service in ovn-controller ovn-controller-vtep ovn-northd; do
        install -p -D -m 0644 \
                        rhel/usr_lib_systemd_system_${service}.service \
                        $RPM_BUILD_ROOT%{_unitdir}/${service}.service
done

install -d -m 0755 $RPM_BUILD_ROOT/%{_sharedstatedir}/ovn

install -d $RPM_BUILD_ROOT%{ovnlibdir}/firewalld/services/
install -p -m 0644 rhel/usr_lib_firewalld_services_ovn-central-firewall-service.xml \
        $RPM_BUILD_ROOT%{ovnlibdir}/firewalld/services/ovn-central-firewall-service.xml
install -p -m 0644 rhel/usr_lib_firewalld_services_ovn-host-firewall-service.xml \
        $RPM_BUILD_ROOT%{ovnlibdir}/firewalld/services/ovn-host-firewall-service.xml

install -d -m 0755 $RPM_BUILD_ROOT%{ovnlibdir}/ocf/resource.d/ovn
ln -s %{_datadir}/ovn/scripts/ovndb-servers.ocf \
      $RPM_BUILD_ROOT%{ovnlibdir}/ocf/resource.d/ovn/ovndb-servers

install -p -D -m 0644 rhel/etc_logrotate.d_ovn \
        $RPM_BUILD_ROOT/%{_sysconfdir}/logrotate.d/ovn

# remove unneeded files.
rm -f $RPM_BUILD_ROOT%{_bindir}/ovs*
rm -f $RPM_BUILD_ROOT%{_bindir}/vtep-ctl
rm -f $RPM_BUILD_ROOT%{_sbindir}/ovs*
rm -f $RPM_BUILD_ROOT%{_mandir}/man1/ovs*
rm -f $RPM_BUILD_ROOT%{_mandir}/man5/ovs*
rm -f $RPM_BUILD_ROOT%{_mandir}/man5/vtep*
rm -f $RPM_BUILD_ROOT%{_mandir}/man7/ovs*
rm -f $RPM_BUILD_ROOT%{_mandir}/man8/ovs*
rm -f $RPM_BUILD_ROOT%{_mandir}/man8/vtep*
rm -rf $RPM_BUILD_ROOT%{_datadir}/ovn/python
rm -f $RPM_BUILD_ROOT%{_datadir}/ovn/scripts/ovs*
rm -rf $RPM_BUILD_ROOT%{_datadir}/ovn/bugtool-plugins
rm -f $RPM_BUILD_ROOT%{_libdir}/*.a
rm -f $RPM_BUILD_ROOT%{_libdir}/*.la
rm -f $RPM_BUILD_ROOT%{_libdir}/pkgconfig/*.pc
rm -f $RPM_BUILD_ROOT%{_includedir}/ovn/*
rm -f $RPM_BUILD_ROOT%{_sysconfdir}/bash_completion.d/ovs-appctl-bashcomp.bash
rm -f $RPM_BUILD_ROOT%{_sysconfdir}/bash_completion.d/ovs-vsctl-bashcomp.bash
rm -rf $RPM_BUILD_ROOT%{_sysconfdir}/logrotate.d/openvswitch
rm -f $RPM_BUILD_ROOT%{_datadir}/ovn/scripts/ovn-bugtool*
rm -f $RPM_BUILD_ROOT/%{_bindir}/ovn-docker-overlay-driver \
        $RPM_BUILD_ROOT/%{_bindir}/ovn-docker-underlay-driver

%check
%if %{with check}
    touch resolv.conf
    export OVS_RESOLV_CONF=$(pwd)/resolv.conf
    if ! make check TESTSUITEFLAGS='%{_smp_mflags}'; then
        cat tests/testsuite.log
        if ! make check TESTSUITEFLAGS='--recheck'; then
            cat tests/testsuite.log
            # Presently a test case - "2796: ovn -- ovn-controller incremental processing"
            # is failing on aarch64 arch. Let's not exit for this arch
            # until we figure out why it is failing.
            # Test case 93: ovn.at:12105       ovn -- ACLs on Port Groups is failing
            # repeatedly on s390x. This needs to be investigated.
            %ifnarch aarch64
            %ifnarch ppc64le
            %ifnarch s390x
                exit 1
            %endif
            %endif
            %endif
        fi
    fi
%endif

%clean
rm -rf $RPM_BUILD_ROOT

%pre central
if [ $1 -eq 1 ] ; then
    # Package install.
    /bin/systemctl status ovn-northd.service >/dev/null
    ovn_status=$?
    rpm -ql openvswitch-ovn-central > /dev/null
    if [[ "$?" = "0" && "$ovn_status" = "0" ]]; then
        # ovn-northd service is running which means old openvswitch-ovn-central
        # is already installed and it will be cleaned up. So start ovn-northd
        # service when posttrans central is called.
        touch %{_localstatedir}/lib/rpm-state/ovn-northd
    fi
fi

%pre host
if [ $1 -eq 1 ] ; then
    # Package install.
    /bin/systemctl status ovn-controller.service >/dev/null
    ovn_status=$?
    rpm -ql openvswitch-ovn-host > /dev/null
    if [[ "$?" = "0" && "$ovn_status" = "0" ]]; then
        # ovn-controller service is running which means old
        # openvswitch-ovn-host is installed and it will be cleaned up. So
        # start ovn-controller service when posttrans host is called.
        touch %{_localstatedir}/lib/rpm-state/ovn-controller
    fi
fi

%pre vtep
if [ $1 -eq 1 ] ; then
    # Package install.
    /bin/systemctl status ovn-controller-vtep.service >/dev/null
    ovn_status=$?
    rpm -ql openvswitch-ovn-vtep > /dev/null
    if [[ "$?" = "0" && "$ovn_status" = "0" ]]; then
        # ovn-controller-vtep service is running which means old
        # openvswitch-ovn-vtep is installed and it will be cleaned up. So
        # start ovn-controller-vtep service when posttrans host is called.
        touch %{_localstatedir}/lib/rpm-state/ovn-controller-vtep
    fi
fi

%preun central
%if 0%{?systemd_preun:1}
    %systemd_preun ovn-northd.service
%else
    if [ $1 -eq 0 ] ; then
        # Package removal, not upgrade
        /bin/systemctl --no-reload disable ovn-northd.service >/dev/null 2>&1 || :
        /bin/systemctl stop ovn-northd.service >/dev/null 2>&1 || :
    fi
%endif

%preun host
%if 0%{?systemd_preun:1}
    %systemd_preun ovn-controller.service
%else
    if [ $1 -eq 0 ] ; then
        # Package removal, not upgrade
        /bin/systemctl --no-reload disable ovn-controller.service >/dev/null 2>&1 || :
        /bin/systemctl stop ovn-controller.service >/dev/null 2>&1 || :
    fi
%endif

%preun vtep
%if 0%{?systemd_preun:1}
    %systemd_preun ovn-controller-vtep.service
%else
    if [ $1 -eq 0 ] ; then
        # Package removal, not upgrade
        /bin/systemctl --no-reload disable ovn-controller-vtep.service >/dev/null 2>&1 || :
        /bin/systemctl stop ovn-controller-vtep.service >/dev/null 2>&1 || :
    fi
%endif

%post
%if %{with libcapng}
if [ $1 -eq 1 ]; then
    sed -i 's:^#OVN_USER_ID=:OVN_USER_ID=:' %{_sysconfdir}/sysconfig/ovn
    sed -i 's:\(.*su\).*:\1 openvswitch openvswitch:' %{_sysconfdir}/logrotate.d/ovn
fi
%endif

%post central
%if 0%{?systemd_post:1}
    %systemd_post ovn-northd.service
%else
    # Package install, not upgrade
    if [ $1 -eq 1 ]; then
        /bin/systemctl daemon-reload >dev/null || :
    fi
%endif

%post host
%if 0%{?systemd_post:1}
    %systemd_post ovn-controller.service
%else
    # Package install, not upgrade
    if [ $1 -eq 1 ]; then
        /bin/systemctl daemon-reload >dev/null || :
    fi
%endif

%post vtep
%if 0%{?systemd_post:1}
    %systemd_post ovn-controller-vtep.service
%else
    # Package install, not upgrade
    if [ $1 -eq 1 ]; then
        /bin/systemctl daemon-reload >dev/null || :
    fi
%endif

%postun

%postun central
%if 0%{?systemd_postun_with_restart:1}
    %systemd_postun_with_restart ovn-northd.service
%else
    /bin/systemctl daemon-reload >/dev/null 2>&1 || :
    if [ "$1" -ge "1" ] ; then
    # Package upgrade, not uninstall
        /bin/systemctl try-restart ovn-northd.service >/dev/null 2>&1 || :
    fi
%endif

%postun host
%if 0%{?systemd_postun_with_restart:1}
    %systemd_postun_with_restart ovn-controller.service
%else
    /bin/systemctl daemon-reload >/dev/null 2>&1 || :
    if [ "$1" -ge "1" ] ; then
        # Package upgrade, not uninstall
        /bin/systemctl try-restart ovn-controller.service >/dev/null 2>&1 || :
    fi
%endif

%postun vtep
%if 0%{?systemd_postun_with_restart:1}
    %systemd_postun_with_restart ovn-controller-vtep.service
%else
    /bin/systemctl daemon-reload >/dev/null 2>&1 || :
    if [ "$1" -ge "1" ] ; then
        # Package upgrade, not uninstall
        /bin/systemctl try-restart ovn-controller-vtep.service >/dev/null 2>&1 || :
    fi
%endif

%posttrans central
if [ $1 -eq 1 ]; then
    # Package install, not upgrade
    if [ -e %{_localstatedir}/lib/rpm-state/ovn-northd ]; then
        rm %{_localstatedir}/lib/rpm-state/ovn-northd
        /bin/systemctl start ovn-northd.service >/dev/null 2>&1 || :
    fi
fi


%posttrans host
if [ $1 -eq 1 ]; then
    # Package install, not upgrade
    if [ -e %{_localstatedir}/lib/rpm-state/ovn-controller ]; then
        rm %{_localstatedir}/lib/rpm-state/ovn-controller
        /bin/systemctl start ovn-controller.service >/dev/null 2>&1 || :
    fi
fi

%posttrans vtep
if [ $1 -eq 1 ]; then
    # Package install, not upgrade
    if [ -e %{_localstatedir}/lib/rpm-state/ovn-controller-vtep ]; then
        rm %{_localstatedir}/lib/rpm-state/ovn-controller-vtep
        /bin/systemctl start ovn-controller-vtep.service >/dev/null 2>&1 || :
    fi
fi

%files
%{_bindir}/ovn-nbctl
%{_bindir}/ovn-sbctl
%{_bindir}/ovn-trace
%{_bindir}/ovn-detrace
%{_bindir}/ovn_detrace.py
%{_bindir}/ovn-appctl
%{_bindir}/ovn-ic-nbctl
%{_bindir}/ovn-ic-sbctl
%{_bindir}/ovn-debug
%dir %{_datadir}/ovn/
%dir %{_datadir}/ovn/scripts/
%{_datadir}/ovn/scripts/ovn-ctl
%{_datadir}/ovn/scripts/ovn-lib
%{_datadir}/ovn/scripts/ovndb-servers.ocf
%{_mandir}/man8/ovn-ctl.8*
%{_mandir}/man8/ovn-appctl.8*
%{_mandir}/man8/ovn-nbctl.8*
%{_mandir}/man8/ovn-ic-nbctl.8*
%{_mandir}/man8/ovn-trace.8*
%{_mandir}/man1/ovn-detrace.1*
%{_mandir}/man7/ovn-architecture.7*
%{_mandir}/man8/ovn-sbctl.8*
%{_mandir}/man8/ovn-ic-sbctl.8*
%{_mandir}/man8/ovn-debug.8*
%{_mandir}/man5/ovn-nb.5*
%{_mandir}/man5/ovn-ic-nb.5*
%{_mandir}/man5/ovn-sb.5*
%{_mandir}/man5/ovn-ic-sb.5*
%dir %{ovnlibdir}/ocf/resource.d/ovn/
%{ovnlibdir}/ocf/resource.d/ovn/ovndb-servers
%config(noreplace) %verify(not md5 size mtime) %{_sysconfdir}/logrotate.d/ovn
%config(noreplace) %verify(not md5 size mtime) %{_sysconfdir}/sysconfig/ovn

%files central
%{_bindir}/ovn-northd
%{_bindir}/ovn-ic
%{_mandir}/man8/ovn-northd.8*
%{_mandir}/man8/ovn-ic.8*
%{_datadir}/ovn/ovn-nb.ovsschema
%{_datadir}/ovn/ovn-ic-nb.ovsschema
%{_datadir}/ovn/ovn-sb.ovsschema
%{_datadir}/ovn/ovn-ic-sb.ovsschema
%{_unitdir}/ovn-northd.service
%{ovnlibdir}/firewalld/services/ovn-central-firewall-service.xml

%files host
%{_bindir}/ovn-controller
%{_mandir}/man8/ovn-controller.8*
%{_unitdir}/ovn-controller.service
%{ovnlibdir}/firewalld/services/ovn-host-firewall-service.xml

%files vtep
%{_bindir}/ovn-controller-vtep
%{_mandir}/man8/ovn-controller-vtep.8*
%{_unitdir}/ovn-controller-vtep.service

%changelog
* Tue May 20 2025 Alexandra Rukomoinikova <arukomoinikova@k2.cloud> - 24.09.2-74
- cksum: Added checksum for pipeline stages.
[Upstream: 3926ba9bb9df0172e4f0185315af1e27e3cb189c]

* Tue May 20 2025 Lucas Vargas Dias \(Dev - MGC - SDN\) <lucas.vdias@luizalabs.com> - 24.09.2-73
- ic: Fix lrp and lsp orphan route learn or advertise.
[Upstream: 27e70cd2c3badc2ffffbdbc6eea764876a350524]

* Wed May 14 2025 Ales Musil <amusil@redhat.com> - 24.09.2-72
- ci: Add permanent fix for /etc/hosts file.
[Upstream: c1db5e7bca32d0a4dbf3a41f5e3e01a8c43d6cf8]

* Mon May 12 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-71
- pinctrl: Remove useless volatile qualifier.
[Upstream: 018cc071642d53801acc446907df8fab02d73ad6]

* Tue May 06 2025 Mark Michelson <mmichels@redhat.com> - 24.09.2-70
- northd: Set REGBIT_CONNTRACK_COMMIT earlier. (#FDP-1321)
[Upstream: f8d6d7b46322d83bbaaacb6970ff15085dd31fcc]

* Tue Apr 29 2025 Ales Musil <amusil@redhat.com> - 24.09.2-69
- contoller, northd: Limit number of claims for virtual ports. (#FDP-443)
[Upstream: c2d34d96ba24dea60d843d633b3794ef3be11146]

* Tue Apr 29 2025 Ales Musil <amusil@redhat.com> - 24.09.2-68
- controller: Remove only commited virtual port binding requests.
[Upstream: a99aa6e2f08c4d34194fae44e0f3068dd8eaa700]

* Tue Apr 29 2025 Ales Musil <amusil@redhat.com> - 24.09.2-67
- inc-engine: Adjust the force recompute API. (#FDP-753)
[Upstream: f0d9df0259f29b817d345f4b77cd1548618225f8]

* Thu Apr 24 2025 Felix Huettner <felix.huettner@stackit.cloud> - 24.09.2-66
- tests: Fix racy hard_age value.
[Upstream: 0f8d255c8765ddfdcfa8a0680bf4f14a37175b3a]

* Wed Apr 23 2025 Rosemarie O'Riorden <rosemarie@redhat.com> - 24.09.2-65
- ovn-nb: Improve docs for nbctl --template lb-add. (#FDP-1066)
[Upstream: cf97cd9152221e0631d97e0794e812ae427a9000]

* Wed Apr 23 2025 Martin Morgenstern <martin.morgenstern@cloudandheat.com> - 24.09.2-64
- ovn-nbctl.8: Document the "--route-table" option.
[Upstream: 2b722a651b7ded4a4c0281fa1fd119cdeccdeb3b]

* Wed Apr 23 2025 Martin Morgenstern <martin.morgenstern@cloudandheat.com> - 24.09.2-63
- ovn-architecture.7: Fix outdated nb_cfg description.
[Upstream: af13b3e2131a71d6622cc9f257b8c636a36ed7be]

* Wed Apr 23 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-62
- tests: Don't hardcode table numbers in the default flows test.
[Upstream: 3c34785edd76cfea353fb065a85d72e6a6435358]

* Tue Apr 15 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-61
- northd: Avoid matching on ct_state.dnat in logical flows. (#FDP-1271)
[Upstream: 9a1e9de500d3e060a29dfc7b7e55e2d840f64e06]

* Tue Apr 15 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-60
- lib: northd: Add a new ct-state-save feature flag.
[Upstream: 410c478850baa562d6d996600fe0dcd50097c91c]

* Tue Apr 15 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-59
- lib: ovn-controller: Add a new ct_state_save() logical action.
[Upstream: 4a1350fea0eaf07feb1274f7f834de705b93e02b]

* Tue Apr 08 2025 Numan Siddique <numans@ovn.org> - 24.09.2-58
- northd: Limit flooding the self originated neigh disc packets.
[Upstream: c05c5655483f7db0a0c584717df71c6bd8bd614d]

* Thu Apr 03 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-57
- northd: Fix network_id computation for IPv6 LRP networks.
[Upstream: c4a7ee0c3e166f2a25b0f8d92c89d87f80bcbfff]

* Thu Apr 03 2025 Rosemarie O'Riorden <rosemarie@redhat.com> - 24.09.2-56
- ovn-nbctl: Add --template option for lb-add. (#FDP-1050)
[Upstream: 48ca151a81f87a3ac9c5a90eef6ecf70f40fc367]

* Thu Apr 03 2025 Frode Nordahl <fnordahl@ubuntu.com> - 24.09.2-55
- tests: Use scapy contrib BFD implementation.
[Upstream: 905433722343700a130b3595aed69b01111f5538]

* Thu Apr 03 2025 Ales Musil <amusil@redhat.com> - 24.09.2-54
- controller, northd: Add command to enable time warp.
[Upstream: 17adb99fcc9832264567768a76a86790920f92ab]

* Wed Apr 02 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-53
- statctrl: Add visibility into how long each stats node run lasts.
[Upstream: 5000c80709a6d2ac6a69d65e36156b3b3f0e335c]

* Tue Apr 01 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-52
- docs: Fix up stage-hint ovn-sb documentation.
[Upstream: c36cfa6861bd6d8154454428eadbad9280397913]

* Tue Apr 01 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-51
- northd: Do not drop ip traffic with destination vip expressed via template vars. (#FDP-988)
[Upstream: 9a417e613b579cbdc316ef46cf6357944fc68b2b]

* Tue Apr 01 2025 Rosemarie O'Riorden <rosemarie@redhat.com> - 24.09.2-50
- northd: Use next-hop network for SNAT when lb_force_snat_ip=router_ip. (#FDP-871)
[Upstream: 73a236071981356cf9420e92a31765bd53313654]

* Mon Mar 31 2025 Frode Nordahl <fnordahl@ubuntu.com> - 24.09.2-49
- ovs: Update the submodule to include python F824 fix.
[Upstream: 561a46e8d7c2defc31beed758e04f4d3b3ff3c81]

* Fri Mar 21 2025 Ales Musil <amusil@redhat.com> - 24.09.2-48
- ci: Add missing llvm package into Fedora.
[Upstream: 39938eedad46b042964fc19023c65e4d60ad2b89]

* Thu Mar 20 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-47
- controller: Redirect traffic for container port. (#FDP-1223)
[Upstream: 02eaf7e710e6ec460c3e9edfef06c0d4cee843fb]

* Thu Mar 20 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-46
- multinode tests: Simplify/Cleanup migration test.
[Upstream: 385ac9a54eb7684c7dc5dda9c84d5641e27a9e04]

* Thu Mar 20 2025 Ales Musil <amusil@redhat.com> - 24.09.2-45
- lb: Make the LB validation consistent.
[Upstream: 8f97a69082b9d53ff56cd5479c3183c88bc1843f]

* Tue Mar 18 2025 Ales Musil <amusil@redhat.com> - 24.09.2-44
- tests: Ignore FDB transaction errors.
[Upstream: 7746a7b87d27acf205de34288c6c6ac568958a5e]

* Tue Mar 18 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-43
- controller: Fix active mac-binding refresh for IPv6.
[Upstream: cec696bb40e51920c54ddeab7bda8e22f99b1e79]

* Fri Mar 14 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-42
- tests: Avoid adding two similar load balancers.
[Upstream: c8af97695f75d0227a1580414ae102948b633837]

* Fri Mar 14 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-41
- Fix missing load balancer hairpin flows.
[Upstream: 411154f0b0d2d3785431417df8b55f305506c360]

* Wed Mar 12 2025 Ales Musil <amusil@redhat.com> - 24.09.2-40
- ci: Bump the Ubuntu image to 24.04.
[Upstream: 218a426d4dca9197792c7ee331499b754c014fd2]

* Tue Mar 11 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-39
- controller: Send ARP/ND for stale mac_bindings entries. (#FDP-1135)
[Upstream: 1ef41a3e17ff368eb360777078b042354da3ba6f]

* Tue Mar 11 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-38
- controller: Introduce send_self_originated_neigh_packet routine.
[Upstream: 582b515c9fa94294b0cea85c4155414a0916b3ed]

* Tue Mar 11 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-37
- controller: Use xxreg1 for lookup_nd_ip() and get_nd() actions.
[Upstream: 8dddd4e003b30ac3670310d24cc7ca55cf3bbf59]

* Tue Mar 11 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-36
- controller: Update OFTABLE_MAC_CACHE_USE for ARP reply generated by the tracked device.
[Upstream: cab3338fd4489b5d5a9a6a1352f5f9a4d754aef3]

* Mon Mar 10 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-35
- containers: Get sparse from the official GitHub mirror.
[Upstream: 299cc5ccfbd6076c9d2b3371776ad18b2790f2ac]

* Tue Mar 04 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-34
- ovs: Update the submodule to v3.4.2.
[Upstream: 378352f6a4803ef7ffdc6c7dec8b3e11e1d1072c]

* Fri Feb 28 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-33
- controller: Avoid potential 100% cpu when ports are postponed.
[Upstream: f5af8f420ef0bad47a674e37a0f9589f7bd3f790]

* Fri Feb 28 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-32
- northd: Fix action parsing in build_lb_vip_actions(). (#FDP-1095)
[Upstream: b8f115437601335f2216eefa274d5de6b34d789b]

* Fri Feb 28 2025 Ales Musil <amusil@redhat.com> - 24.09.2-31
- actions: Make sure all action opcodes have string representation.
[Upstream: bb8c9fcc611b2adcf088e5ec7ff0f9f538149db0]

* Wed Feb 26 2025 Ales Musil <amusil@redhat.com> - 24.09.2-30
- northd: Prevent assert with wrong LSP configuration.
[Upstream: 50a09ea020620640ec50ec8096b3e6ab16c931eb]

* Thu Feb 20 2025 Lucas Vargas Dias <lucas.vdias@luizalabs.com> - 24.09.2-29
- ic: Fix denylist for IPv6 with same prefix length.
[Upstream: 9254736b5dff93880aad5625df9a7478c30636aa]

* Thu Feb 20 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-28
- tests: Fix conntrack not being flushed between tests.
[Upstream: c33b46bf91bf9a93563eab39fa8c02a4b42abd68]

* Thu Feb 20 2025 Felix Huettner <felix.huettner@stackit.cloud> - 24.09.2-27
- northd: Fix onesided LRP peers.
[Upstream: 9d6e4c1ef22a65e6918184788852acd18a206a1a]

* Wed Feb 19 2025 Numan Siddique <numans@ovn.org> - 24.09.2-26
- northd: Fix missing tier related ACL flows. (#FDP-1154)
[Upstream: 58213ce91d394af286f2e1f9e7ff4e35329342f2]

* Tue Feb 18 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-25
- controller: Support migration of container ports. (#FDP-1037)
[Upstream: 71c36f598e29cb02e95f15e34707299204a3c8d0]

* Tue Feb 18 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-24
- controller: Also log port up for container ports.
[Upstream: 4039be21627701442220907174e2fda691ef94aa]

* Tue Feb 18 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-23
- Revert "ovn-controller: Remove monitor all of chassis private."
[Upstream: 9352ab25fc0f75e8692d3034a9067ab75ab0e90b]

* Thu Feb 13 2025 Dumitru Ceara <dceara@redhat.com> - 24.09.2-22
- controller: Update ovn-monitor-all documentation.
[Upstream: 0ce97508f9d2a66f277d35e4610c6b912cbe08b8]

* Thu Feb 13 2025 Ales Musil <amusil@redhat.com> - 24.09.2-21
- pinctrl: Prevent leak of mac_binding and fdb struct.
[Upstream: bcd382d3a51ff6076bc48239a13f7fa2fa93d285]

* Thu Feb 13 2025 Lucas Vargas Dias <lucas.vdias@luizalabs.com> - 24.09.2-20
- ovn-controller: Remove monitor all of chassis private.
[Upstream: 4781de35ad73b585ea756aa6f4808d6904f13c73]

* Thu Feb 06 2025 Han Zhou <hzhou@ovn.org> - 24.09.2-19
- ovn-controller: Enforce ovn-encap-ip-default for non-lsp traffic.
[Upstream: 05e32df9f0e17beed99c332febba031e497fbb94]

* Wed Feb 05 2025 Ales Musil <amusil@redhat.com> - 24.09.2-18
- controller: Omit alert for FDB and MAC binding timestamp.
[Upstream: 2f1279e9b055fdadde464401c1ba8f14f94a7a88]

* Tue Feb 04 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-17
- mac-cache: Fix expiration of active FDB entry due to skipped update. (#FDP-1132)
[Upstream: aac52632d011a998872925fae98f67bc53f7c0a3]

* Tue Feb 04 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-16
- mac-cache: Fix expiration of active MAC binding due to skipped update. (#FDP-1130)
[Upstream: bcdc178176d3caec0271f849f429b7d2123c28c5]

* Tue Feb 04 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-15
- mac-cache: Fix MAC binding entry lookup for timestamp refresh. (#FDP-1131)
[Upstream: e574725207d74cbe5154e5e3456610a8bff2ff80]

* Tue Feb 04 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-14
- tests: Fix use of bash arrays in MAC binding tests.
[Upstream: dd3848e81442971125fa29ce4c036957b2e3e5ca]

* Tue Feb 04 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-13
- tests: Fix incorrect invocations of send_garp.
[Upstream: 09d11179296ed341a4c38e010580092d58779455]

* Wed Jan 29 2025 Ales Musil <amusil@redhat.com> - 24.09.2-12
- northd: Do not attempt to install LS flows for LR IGMP group.
[Upstream: 97d908128c240f25b0ba92016584c228c7db76d8]

* Wed Jan 29 2025 Lorenzo Bianconi <lorenzo.bianconi@redhat.com> - 24.09.2-11
- northd: Trigger a full recompute if lb neigh_mode option is updated. (#FDP-1054)
[Upstream: 68c84b32977a630b6ddd33da327290309dc76f71]

* Fri Jan 24 2025 Xavier Simonart <xsimonar@redhat.com> - 24.09.2-10
- tests: Fix flaky "ovn-controller: Multiple OVS interfaces ...".
[Upstream: c09c714a6beb413c479983d2a301411e81d89f71]

* Fri Jan 24 2025 Ilya Maximets <i.maximets@ovn.org> - 24.09.2-9
- controller: Fix IPv6 dp flow explosion by setting flow table prefixes. (#FDP-1024)
[Upstream: 8d64f2b7dcef24d175151ba5e0732281cdeb6d54]

* Thu Jan 23 2025 Frode Nordahl <fnordahl@ubuntu.com> - 24.09.2-8
- ic: Fix NULL ptr deref on log of duplicate routes.
[Upstream: 5a19ae8fa2965e4bf6864f84dfd1adef85ba4b13]

* Tue Jan 21 2025 Mark Michelson <mmichels@redhat.com> - 24.09.2-7
- Prepare for 24.09.3.
[Upstream: 0a899586b9ec222b335a956021971de1c2dd2312]

