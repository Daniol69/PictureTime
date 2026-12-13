################################################################################
#
# picturetime-app
#
################################################################################

PICTURETIME_APP_VERSION = 1.0
PICTURETIME_APP_SITE = $(BR2_EXTERNAL_PICTURETIME_PATH)/../app
PICTURETIME_APP_SITE_METHOD = local
PICTURETIME_APP_LICENSE = Proprietary
PICTURETIME_APP_DEPENDENCIES = libcamera libgpiod2 tiff libdrm host-pkgconf
PICTURETIME_APP_CONF_OPTS = -DPT_HOST_ONLY=OFF

$(eval $(cmake-package))
