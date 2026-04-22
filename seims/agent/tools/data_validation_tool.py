# coding:utf-8
"""DataValidationTool — validate input data completeness before preprocessing.

Checks for required files, CRS consistency, extent overlap, and lookup table completeness.
"""
from __future__ import absolute_import, unicode_literals

import os

from agent.tools.base_tool import BaseTool
from agent.core.context import AgentContext


class DataValidationTool(BaseTool):
    """Validate basin input data directory structure."""

    name = "DataValidationTool"

    # Default required files for a SEIMS storm model
    DEFAULT_REQUIRED_FILES = [
        "DEM.tif", "SOILTYPE.tif", "LANDUSE.tif",
        "subbasin.tif", "stream.tif",
        "meteorology", "observed", "lookup",
    ]

    def execute(self, inputs: dict, context: AgentContext) -> dict:
        """
        inputs:
          - required_files: list of filenames/dirs to check
          - check_crs: verify all rasters share same CRS
          - check_extent_overlap: verify rasters have overlapping extents
        """
        data_dir = context.basin_data_dir
        required = inputs.get("required_files", self.DEFAULT_REQUIRED_FILES)
        check_crs = inputs.get("check_crs", True)
        check_extent = inputs.get("check_extent_overlap", True)

        checks = {
            "required_files_exist": self._check_files(data_dir, required),
            "crs_consistent": "skipped" if not check_crs else self._check_crs(data_dir),
            "extent_overlap": "skipped" if not check_extent else self._check_extent(data_dir),
        }

        passed = all(
            v is True or v == "skipped" for v in checks.values()
        )

        missing = []
        for check_name, result in checks.items():
            if result is not True and result != "skipped":
                missing.append("%s: %s" % (check_name, result))

        if not passed:
            print("[DataValidation] FAILED: %s" % "; ".join(missing))
        else:
            print("[DataValidation] All checks passed.")

        return {
            "passed": passed,
            "checks": checks,
            "missing": missing,
        }

    @staticmethod
    def _check_files(data_dir: str, required: list) -> bool:
        """Check that all required files/directories exist."""
        for name in required:
            path = os.path.join(data_dir, name)
            if not os.path.exists(path):
                return "missing: %s" % name
        return True

    @staticmethod
    def _check_crs(data_dir: str):
        """Check CRS consistency across raster files using GDAL."""
        try:
            from osgeo import gdal, osr
            raster_files = [f for f in os.listdir(data_dir) if f.lower().endswith(".tif")]
            if len(raster_files) < 2:
                return True
            crss = []
            for f in raster_files[:10]:
                path = os.path.join(data_dir, f)
                ds = gdal.Open(path)
                if ds:
                    proj = ds.GetProjection()
                    if proj:
                        srs = osr.SpatialReference(wkt=proj)
                        crss.append(srs.GetAttrValue("AUTHORITY", 1) if srs else "unknown")
                    else:
                        crss.append("none")
                    ds = None
            unique_crs = set(c for c in crss if c != "none")
            if len(unique_crs) > 1:
                return "inconsistent CRS: %s" % ", ".join(unique_crs)
            return True
        except ImportError:
            return "skipped (GDAL not available)"
        except Exception as e:
            return "unable to check CRS: %s" % str(e)

    @staticmethod
    def _check_extent(data_dir: str):
        """Check that all rasters have matching extents."""
        try:
            from osgeo import gdal
            raster_files = [f for f in os.listdir(data_dir) if f.lower().endswith(".tif")]
            if len(raster_files) < 2:
                return True
            extents = []
            for f in raster_files[:10]:
                path = os.path.join(data_dir, f)
                ds = gdal.Open(path)
                if ds:
                    geo = ds.GetGeoTransform()
                    xsize = ds.RasterXSize
                    ysize = ds.RasterYSize
                    extent = (geo[0], geo[3], geo[0] + geo[1] * xsize, geo[3] + geo[5] * ysize)
                    extents.append(extent)
                    ds = None
            if not extents:
                return True
            # Check if all extents are approximately equal (within 1 pixel tolerance)
            first = extents[0]
            for ext in extents[1:]:
                if any(abs(a - b) > abs(geo[1]) for a, b in zip(first, ext)):
                    return "raster extents do not match"
            return True
        except ImportError:
            return "skipped (GDAL not available)"
        except Exception as e:
            return "unable to check extent: %s" % str(e)
