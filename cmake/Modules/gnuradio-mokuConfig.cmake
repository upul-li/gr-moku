find_package(PkgConfig)

PKG_CHECK_MODULES(PC_GR_MOKU gnuradio-moku)

FIND_PATH(
    GR_MOKU_INCLUDE_DIRS
    NAMES gnuradio/moku/api.h
    HINTS $ENV{MOKU_DIR}/include
        ${PC_MOKU_INCLUDEDIR}
    PATHS ${CMAKE_INSTALL_PREFIX}/include
          /usr/local/include
          /usr/include
)

FIND_LIBRARY(
    GR_MOKU_LIBRARIES
    NAMES gnuradio-moku
    HINTS $ENV{MOKU_DIR}/lib
        ${PC_MOKU_LIBDIR}
    PATHS ${CMAKE_INSTALL_PREFIX}/lib
          ${CMAKE_INSTALL_PREFIX}/lib64
          /usr/local/lib
          /usr/local/lib64
          /usr/lib
          /usr/lib64
          )

include("${CMAKE_CURRENT_LIST_DIR}/gnuradio-mokuTarget.cmake")

INCLUDE(FindPackageHandleStandardArgs)
FIND_PACKAGE_HANDLE_STANDARD_ARGS(GR_MOKU DEFAULT_MSG GR_MOKU_LIBRARIES GR_MOKU_INCLUDE_DIRS)
MARK_AS_ADVANCED(GR_MOKU_LIBRARIES GR_MOKU_INCLUDE_DIRS)
