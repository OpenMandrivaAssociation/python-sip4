# extracted from sip.h, SIP_API_MAJOR_NR SIP_API_MINOR_NR defines
%define sip_api_major 11
%define sip_api_minor 1
%define sip_api       %{sip_api_major}.%{sip_api_minor}

Summary:	Old version of the SIP Python bindings generator
Name:		python-sip4
Version:	4.19.25
Release:	5
Group:		Development/Python
License:	GPLv2+
Url:		https://www.riverbankcomputing.co.uk/software/sip/intro
Source0:	https://www.riverbankcomputing.com/static/Downloads/sip/%{version}/sip-%{version}.tar.gz
Source1:	python-sip4.rpmlintrc
Source10:	sip-wrapper.sh
BuildRequires:	pkgconfig(bzip2)
BuildRequires:	pkgconfig(python3)
BuildRequires:	python-setuptools
BuildRequires:	make
Obsoletes:	sip < %{version}
Obsoletes:	sip-devel < %{version}
Provides:	sip-api(%{sip_api_major}) = %{sip_api}
# Don't use exceptions_off - it breaks calibre and doesn't really
# help much with modern compilers
Patch0:		sip-4.19.24-exceptions.patch
# Fix build with python >= 3.11
Patch1:		https://aur.archlinux.org/cgit/aur.git/plain/0001-Fix-compilation-against-Python-3.11.patch?h=python-sip-pyqt4#/sip4-python-3.11.patch
# Python 3.15 removed PyWeakref_GetObject
Patch2:		sip-4.19.25-pyweakref.patch
# make install should not strip (by default), kills -debuginfo
Patch50:	sip-4.18-no_strip.patch
# Avoid hardcoding sip.so (needed for wxpython's siplib.so)
Patch53:	sip-4.19.18-no_hardcode_sip_so.patch

%description
SIP is a tool that makes it very easy to create Python bindings
for C and C++ libraries. It was originally developed to create PyQt,
the Python bindings for the Qt toolkit, but can be used to
create bindings for any C or C++ library.

%files
%{_bindir}/sip
%{py_platsitedir}/s*
%{py_incdir}/sip.h
%{_sysconfdir}/rpm/macros.d/sip.macros

#------------------------------------------------------------
%package -n python-sip4-qt5
Summary:	Riverbanks' python sip Qt5

%description -n python-sip4-qt5
Python sip bindings for Qt5.

%files -n python-sip4-qt5
%{py_platsitedir}/PyQt5*

#------------------------------------------------------------
%package -n python-sip4-wx
Summary:	Riverbanks' python sip Wx

%description -n python-sip4-wx
Python sip bindings for WxWidgets.

%files -n python-sip4-wx
%{py_platsitedir}/wx
#------------------------------------------------------------

%prep
%autosetup -p1 -n sip-%{version}

# Check API minor/major numbers
export real_api_major=`grep SIP_API_MAJOR_NR siplib/sip.h.in|head -n1|awk -F' ' '{print $3}'`
export real_api_minor=`grep SIP_API_MINOR_NR siplib/sip.h.in|head -n1|awk -F' ' '{print $3}'`
if [ $real_api_major -ne %{sip_api_major} ]; then
    echo 'Wrong spi major specified: Should be' $real_api_major ', but set' %{sip_api_major}
    exit 1
fi
if [ $real_api_minor -ne %{sip_api_minor} ]; then
    echo 'Wrong spi minor specified: Should be' $real_api_minor ', but set' %{sip_api_minor}
    exit 1
fi

#  Don't use X11R6 prefix for includes neither libraries by default.
for file in specs/linux-*; do
    perl -p -i -e "s@/X11R6/@/@g" $file
done

%build

for i in python3 qt5-python3 wx-python3; do
	[ "$i" = "wx-python3" ] && sed -i -e 's|target = sip|target = siplib|g' siplib/siplib.sbf || :

	mkdir BUILD-$i
	cd BUILD-$i

	LFLAGS="%{ldflags} -lpython%{pyver}"
	echo $i |grep -q qt5 && EXT="--sip-module PyQt5.sip" || EXT=""
	echo $i |grep -q wx && EXT="--sip-module=wx.siplib" || :
	echo $i |grep -q -- - && EXT="$EXT --no-tools"

	python ../configure.py --no-dist-info $EXT CC="%_cc" CFLAGS="%{optflags} -fPIC" CXX="%{__cxx}" LINK="%{__cxx}" LINK_SHLIB="%{__cxx}" LFLAGS="$LFLAGS"
	%make_build CC=%{__cc} CXX=%{__cxx} CFLAGS="%{optflags} -fPIC" CXXFLAGS="%{optflags} -fPIC" LIBS="$LFLAGS"
	cd ..
done
sed -i -e 's|target = siplib|target = sip|g' siplib/siplib.sbf

%install
for i in wx-python3 qt5-python3 python3; do
	cd BUILD-$i
	%make_install
	cd ..
done

mkdir -p %{buildroot}%{_sysconfdir}/rpm/macros.d/
cat > %{buildroot}%{_sysconfdir}/rpm/macros.d/sip.macros << EOF
# extracted from sip.h, SIP_API_MAJOR_NR SIP_API_MINOR_NR defines
%%sip_api_major %{sip_api_major}
%%sip_api_minor %{sip_api_minor}
%%sip_api       %{sip_api_major}.%{sip_api_minor}
EOF
