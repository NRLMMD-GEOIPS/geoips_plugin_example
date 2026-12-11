# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""
Data manipulation steps for "89H" product.

This algorithm expects Brightness Temperatures in units of degrees Kelvin
"""

from geoips.interfaces.class_based.algorithms import BaseAlgorithmPlugin

import logging

LOG = logging.getLogger(__name__)

KtoC_conversion = -273.15


class SingleChannelTestAlgorithmPlugin(BaseAlgorithmPlugin):
    """Single Channel Test algorithm plugin class."""

    interface = "algorithms"
    family = "list_numpy_to_numpy"
    name = "single_channel_test"

    def call(
        self,
        arrays,
        output_data_range,
        input_units=None,
        output_units=None,
        min_outbounds="crop",
        max_outbounds="crop",
        norm=False,
        inverse=False,
        sun_zen_correction=False,
        mask_night=False,
        min_day_zen=None,
        mask_day=False,
        max_night_zen=None,
        gamma_list=None,
        scale_factor=None,
    ):
        """Apply a data range and requested corrections to a single channel product.

        Parameters
        ----------
            arrays (list[numpy.ndarray]) :
                * list of numpy.ndarray or numpy.MaskedArray of channel data and other
                  variables, in order of sensor "variables" list
                * Channel data: Degrees Kelvin
            output_data_range (list[float]) :
                * list of min and max value for output data product
            input_units (str) : DEFAULT None
                * Units of input data, for applying necessary conversions
            output_units (str) : DEFAULT None
                * Units of output data, for applying necessary conversions
            min_outbounds (str) : DEFAULT 'crop'
                * Method to use when applying bounds.  Valid values are:
                    * retain: keep all pixels as is
                    * mask: mask all pixels that are out of range
                    * crop: set all out of range values to either min_val or max_val
                      as appropriate
            max_outbounds (str) : DEFAULT 'crop'
                * Method to use when applying bounds.  Valid values are:
                    * retain: keep all pixels as is
                    * mask: mask all pixels that are out of range
                    * crop: set all out of range values to either min_val or max_val
                      as appropriate
            norm (bool) : DEFAULT True
                * Boolean flag indicating whether to normalize (True) or not (False)
                    * If True, returned data will be in the range from 0 to 1
                    * If False, returned data will be in the range from min_val to max_val
            inverse (bool) : DEFAULT True
                * Boolean flag indicating whether to inverse (True) or not (False)
                    * If True, returned data will be inverted
                    * If False, returned data will not be inverted


        Returns
        -------
            numpy.ndarray : numpy.ndarray or numpy.MaskedArray of appropriately scaled
                            channel data, in units "output_units".
        """
        data = arrays[0]

        if min_day_zen and len(arrays) == 2:
            from geoips.data_manipulations.info import percent_unmasked
            from geoips.data_manipulations.corrections import mask_night

            sun_zenith = arrays[1]
            LOG.info("Percent unmasked day/night %s", percent_unmasked(data))
            data = mask_night(data, sun_zenith, min_day_zen)
            LOG.info("Percent unmasked day only %s", percent_unmasked(data))

        if mask_day and max_night_zen and len(arrays) == 2:
            from geoips.data_manipulations.info import percent_unmasked
            from geoips.data_manipulations.corrections import mask_day

            sun_zenith = arrays[1]
            LOG.info("Percent unmasked day/night %s", percent_unmasked(data))
            data = mask_day(data, sun_zenith, max_night_zen)
            LOG.info("Percent unmasked night only %s", percent_unmasked(data))

        if sun_zen_correction and len(arrays) == 2:
            sun_zenith = arrays[1]
            from geoips.data_manipulations.corrections import (
                apply_solar_zenith_correction,
            )

            data = apply_solar_zenith_correction(data, sun_zenith)

        if gamma_list is not None:
            from geoips.data_manipulations.corrections import apply_gamma

            for gamma in gamma_list:
                data = apply_gamma(data, gamma)

        if scale_factor is not None:
            from geoips.data_manipulations.corrections import apply_scale_factor

            data = apply_scale_factor(data, scale_factor)

        from geoips.data_manipulations.conversions import unit_conversion

        data = unit_conversion(data, input_units, output_units)

        from geoips.data_manipulations.corrections import apply_data_range

        data = apply_data_range(
            data,
            min_val=output_data_range[0],
            max_val=output_data_range[1],
            min_outbounds=min_outbounds,
            max_outbounds=max_outbounds,
            norm=norm,
            inverse=inverse,
        )

        return data


PLUGIN_CLASS = SingleChannelTestAlgorithmPlugin
