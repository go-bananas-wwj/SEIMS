"""Read and write of raster data

    @author   : Liangjun Zhu

    @changelog:
    - 22-06-07 - lj - Initial wrapper of mask_rasterio.
    - 26-04-22 - py - Pure Python implementation for MASK mode using GDAL.
    - 26-04-22 - py - Add MongoDB GridFS support for MASK and MASKDEC modes.
"""
from __future__ import absolute_import, unicode_literals
from six import string_types

import os
import struct
from io import open

import numpy as np
from osgeo import gdal
from pygeoc.utils import UtilClass, FileClass, is_string


def _str_to_gdal_dtype(dtype_str):
    """Convert string datatype to GDAL datatype."""
    dtype_map = {
        'INT8': gdal.GDT_Byte,
        'BYTE': gdal.GDT_Byte,
        'UINT8': gdal.GDT_Byte,
        'INT16': gdal.GDT_Int16,
        'UINT16': gdal.GDT_UInt16,
        'INT32': gdal.GDT_Int32,
        'UINT32': gdal.GDT_UInt32,
        'FLOAT': gdal.GDT_Float32,
        'FLOAT32': gdal.GDT_Float32,
        'DOUBLE': gdal.GDT_Float64,
        'FLOAT64': gdal.GDT_Float64,
    }
    if dtype_str is None or dtype_str == '':
        return gdal.GDT_Float32
    return dtype_map.get(str(dtype_str).upper(), gdal.GDT_Float32)


def _str_to_numpy_dtype(dtype_str):
    """Convert string datatype to numpy dtype."""
    dtype_map = {
        'DOUBLE': np.float64,
        'FLOAT64': np.float64,
        'FLOAT': np.float32,
        'FLOAT32': np.float32,
        'INT32': np.int32,
        'INT': np.int32,
        'INT16': np.int16,
        'INT8': np.int8,
        'UINT32': np.uint32,
        'UINT16': np.uint16,
        'UINT8': np.uint8,
        'BYTE': np.uint8,
    }
    if dtype_str is None or dtype_str == '':
        return np.float32
    return dtype_map.get(str(dtype_str).upper(), np.float32)


def _str_to_pack_fmt(dtype_str):
    """Convert string datatype to struct pack format character."""
    fmt_map = {
        'DOUBLE': 'd',
        'FLOAT64': 'd',
        'FLOAT': 'f',
        'FLOAT32': 'f',
        'INT32': 'i',
        'INT': 'i',
        'INT16': 'h',
        'INT8': 'b',
        'UINT32': 'I',
        'UINT16': 'H',
        'UINT8': 'B',
        'BYTE': 'B',
    }
    if dtype_str is None or dtype_str == '':
        return 'f'
    return fmt_map.get(str(dtype_str).upper(), 'f')


def _get_bson_value(meta, key, default=None):
    """Get a value from GridFS metadata, handling both int and double BSON types."""
    if key not in meta:
        return default
    val = meta[key]
    if hasattr(val, 'dtype'):
        return val.item()
    return val


def _read_gridfs_raster(gfs, filename, mask_arr, mask_nodata, include_nodata):
    """Read a raster from MongoDB GridFS and return as numpy array.

    Args:
        gfs: gridfs.GridFS instance
        filename: GridFS filename
        mask_arr: mask raster numpy array
        mask_nodata: nodata value of mask raster
        include_nodata: whether the GridFS file includes nodata cells

    Returns:
        tuple: (numpy array, nodata_value, out_datatype_str)
    """
    if not gfs.exists(filename=filename):
        raise ValueError('GridFS file not found: %s' % filename)

    gridfile = gfs.get_last_version(filename=filename)
    meta = gridfile.metadata or {}

    nrows = int(_get_bson_value(meta, 'NROWS', 0))
    ncols = int(_get_bson_value(meta, 'NCOLS', 0))
    layers = int(_get_bson_value(meta, 'LAYERS', 1))
    cellsnum = int(_get_bson_value(meta, 'CELLSNUM', nrows * ncols))
    nodata_value = float(_get_bson_value(meta, 'NODATA_VALUE', -9999.0))
    dtype_str = _get_bson_value(meta, 'DATATYPE_OUT', '') or _get_bson_value(meta, 'DATATYPE', 'FLOAT')
    gfs_include_nodata = str(_get_bson_value(meta, 'INCLUDE_NODATA', 'TRUE')).upper() == 'TRUE'

    np_dtype = _str_to_numpy_dtype(dtype_str)
    pack_fmt = _str_to_pack_fmt(dtype_str)

    raw_data = gridfile.read()
    expected_bytes = cellsnum * layers * struct.calcsize(pack_fmt)
    if len(raw_data) != expected_bytes:
        raise ValueError('GridFS data size mismatch for %s: expected %d, got %d' %
                         (filename, expected_bytes, len(raw_data)))

    flat = np.frombuffer(raw_data, dtype=np_dtype)

    if mask_arr is None:
        if layers > 1:
            return flat.reshape((nrows, ncols, layers)), nodata_value, dtype_str
        return flat.reshape((nrows, ncols)), nodata_value, dtype_str

    # If the GridFS data does not include nodata, scatter values back to full grid
    if not gfs_include_nodata:
        if layers > 1:
            full = np.full((nrows, ncols, layers), nodata_value, dtype=np_dtype)
            valid_mask = ~np.isclose(mask_arr, mask_nodata) if mask_nodata is not None else np.ones(mask_arr.shape, dtype=bool)
            valid_idx = np.where(valid_mask.ravel())[0]
            if len(valid_idx) != cellsnum:
                raise ValueError('Valid cell count mismatch: mask has %d, GridFS has %d' %
                                 (len(valid_idx), cellsnum))
            flat_2d = flat.reshape((cellsnum, layers))
            for lyr in range(layers):
                full_flat = full[:, :, lyr].ravel()
                full_flat[valid_idx] = flat_2d[:, lyr]
                full[:, :, lyr] = full_flat.reshape((nrows, ncols))
        else:
            full = np.full((nrows, ncols), nodata_value, dtype=np_dtype)
            valid_mask = ~np.isclose(mask_arr, mask_nodata) if mask_nodata is not None else np.ones(mask_arr.shape, dtype=bool)
            valid_idx = np.where(valid_mask.ravel())[0]
            if len(valid_idx) != cellsnum:
                raise ValueError('Valid cell count mismatch: mask has %d, GridFS has %d' %
                                 (len(valid_idx), cellsnum))
            full_flat = full.ravel()
            full_flat[valid_idx] = flat
            full = full_flat.reshape((nrows, ncols))
        return full, nodata_value, dtype_str

    # GridFS includes nodata: full grid stored directly
    if layers > 1:
        return flat.reshape((nrows, ncols, layers)), nodata_value, dtype_str
    return flat.reshape((nrows, ncols)), nodata_value, dtype_str


def _write_gridfs_raster(gfs, filename, arr, mask_arr, mask_nodata, geotransform,
                         projection, include_nodata, nodata_value, out_datatype,
                         valid_mask=None):
    """Write a numpy array to MongoDB GridFS with proper metadata.

    Args:
        gfs: gridfs.GridFS instance
        filename: GridFS filename
        arr: numpy array (2D or 3D)
        mask_arr: mask raster numpy array (used if valid_mask is None)
        mask_nodata: nodata value of mask raster (used if valid_mask is None)
        geotransform: GDAL geotransform tuple
        projection: WKT projection string
        include_nodata: whether to store all cells or only valid cells
        nodata_value: nodata value to use
        out_datatype: string datatype for output (e.g., 'DOUBLE', 'FLOAT')
        valid_mask: optional boolean array indicating valid cells (overrides mask_arr)
    """
    from gridfs import GridFS

    nrows, ncols = arr.shape[:2]
    layers = 1 if arr.ndim == 2 else arr.shape[2]
    cellsize = geotransform[1]
    xllcenter = geotransform[0] + 0.5 * cellsize
    yllcenter = geotransform[3] + (nrows - 0.5) * geotransform[5]

    np_dtype = _str_to_numpy_dtype(out_datatype)
    pack_fmt = _str_to_pack_fmt(out_datatype)

    if valid_mask is None:
        if mask_nodata is not None and mask_arr is not None:
            valid_mask = ~np.isclose(mask_arr, mask_nodata)
        else:
            valid_mask = np.ones((nrows, ncols), dtype=bool)

    if include_nodata:
        cellsnum = nrows * ncols
        if arr.dtype != np_dtype:
            data_arr = arr.astype(np_dtype)
        else:
            data_arr = arr
    else:
        cellsnum = int(np.sum(valid_mask))
        if arr.ndim == 2:
            data_arr = arr[valid_mask].astype(np_dtype)
        else:
            # For 3D arrays, extract valid cells for all layers
            valid_idx = np.where(valid_mask.ravel())[0]
            flat = arr.reshape((nrows * ncols, layers))
            data_arr = flat[valid_idx, :].astype(np_dtype)

    # Flatten in row-major order (C order)
    if arr.ndim == 2:
        flat_data = data_arr.ravel(order='C')
    else:
        # For multi-layer, interleave layers per cell: [cell0_lyr0, cell0_lyr1, ..., cell1_lyr0, ...]
        # C++ stores as: data1d[tmprc * lyrs + ilyr]
        # So for each cell position, store all layers consecutively
        if include_nodata:
            flat_data = np.zeros(nrows * ncols * layers, dtype=np_dtype)
            for lyr in range(layers):
                flat_data[lyr::layers] = data_arr[:, :, lyr].ravel(order='C')
        else:
            flat_data = np.zeros(cellsnum * layers, dtype=np_dtype)
            for lyr in range(layers):
                flat_data[lyr::layers] = data_arr[:, lyr]

    raw_bytes = struct.pack('<%d%s' % (len(flat_data), pack_fmt), *flat_data.tolist())

    metadata = {
        'NCOLS': ncols,
        'NROWS': nrows,
        'NODATA_VALUE': float(nodata_value),
        'XLLCENTER': float(xllcenter),
        'YLLCENTER': float(yllcenter),
        'CELLSIZE': float(cellsize),
        'LAYERS': layers,
        'CELLSNUM': cellsnum,
        'DATATYPE_OUT': str(out_datatype),
        'DATATYPE': str(out_datatype),
        'INCLUDE_NODATA': 'TRUE' if include_nodata else 'FALSE',
        'SRS': str(projection) if projection else '',
        'MASK_NAME': '',
        'PARAM_ABSTRACTION_TYPE': 'PHYSICAL',
    }

    # Delete existing file if present
    if gfs.exists(filename=filename):
        old = gfs.get_last_version(filename=filename)
        gfs.delete(old._id)

    gfs.put(raw_bytes, filename=filename, metadata=metadata)


def _parse_reclass(reclass_str):
    """Parse reclassification string into dict.

    Format: origin1:new1,origin2:new2,...
    For multi-layer outputs, new values are pipe-separated.
    Returns dict mapping int origin -> list of float new values.
    """
    if not reclass_str:
        return {}
    result = {}
    for item in reclass_str.split(','):
        if not item:
            continue
        if ':' not in item:
            continue
        origin, new = item.split(':', 1)
        try:
            origin_key = int(origin)
        except ValueError:
            continue
        new_vals = [float(v) for v in new.split('|')]
        result[origin_key] = new_vals
    return result


def _mask_rasterio_python(maskfile, parsed_inout, mongoargs=None, include_nodata=True, mode='MASK'):
    """Pure Python implementation of mask_rasterio.

    Supports:
    - File-based MASK mode (existing)
    - MongoDB-based MASK mode (read GridFS -> write file)
    - MongoDB-based MASKDEC mode (read file -> reclassify -> write GridFS subsets)
    """
    # Load mask raster
    mask_ds = gdal.Open(maskfile)
    if mask_ds is None:
        raise ValueError('Cannot open mask raster: %s' % maskfile)

    mask_band = mask_ds.GetRasterBand(1)
    mask_arr = mask_band.ReadAsArray()
    mask_nodata = mask_band.GetNoDataValue()
    mask_gt = mask_ds.GetGeoTransform()
    mask_proj = mask_ds.GetProjection()
    mask_width = mask_ds.RasterXSize
    mask_height = mask_ds.RasterYSize

    # Compute mask bounds
    xmin = mask_gt[0]
    ymax = mask_gt[3]
    xmax = mask_gt[0] + mask_gt[1] * mask_width
    ymin = mask_gt[3] + mask_gt[5] * mask_height

    use_mongo = (mongoargs is not None and isinstance(mongoargs, list) and len(mongoargs) >= 4)
    gfs = None
    if use_mongo:
        from pymongo import MongoClient
        from gridfs import GridFS
        client = MongoClient(mongoargs[0], int(mongoargs[1]))
        db = client[mongoargs[2]]
        gfs = GridFS(db, mongoargs[3])

    for inout in parsed_inout:
        infile = inout.get('-in')
        outfile = inout.get('-out')
        default_value = inout.get('-default')
        nodata_value = inout.get('-nodata')
        out_datatype = inout.get('-outdatatype')
        reclass_str = inout.get('-reclass')

        if not infile:
            print('WARNING: Skip empty input in mask_rasterio')
            continue
        if not outfile:
            print('WARNING: Skip empty output in mask_rasterio')
            continue

        # Parse default and nodata values
        try:
            default_val = float(default_value) if default_value not in (None, '') else -9999.0
        except (ValueError, TypeError):
            default_val = -9999.0

        try:
            nodata_val = float(nodata_value) if nodata_value not in (None, '') else default_val
        except (ValueError, TypeError):
            nodata_val = default_val

        gdal_dtype = _str_to_gdal_dtype(out_datatype)
        np_dtype = _str_to_numpy_dtype(out_datatype)

        print('mask_rasterio (Python): %s -> %s' % (infile, outfile))

        is_gridfs_input = use_mongo and not os.path.exists(infile)
        is_gridfs_output = use_mongo and mode.upper() == 'MASKDEC'

        if is_gridfs_input:
            # Read from GridFS
            arr, gfs_nodata, gfs_dtype = _read_gridfs_raster(
                gfs, infile, mask_arr, mask_nodata, include_nodata)
            if out_datatype is None or out_datatype == '':
                np_dtype = _str_to_numpy_dtype(gfs_dtype)
                gdal_dtype = _str_to_gdal_dtype(gfs_dtype)
            nodata_val = gfs_nodata

            # Apply mask
            if mask_nodata is not None and mask_arr is not None:
                if include_nodata:
                    arr[np.isclose(mask_arr, mask_nodata)] = nodata_val
                else:
                    arr[np.isclose(mask_arr, mask_nodata)] = default_val

            # Write output GeoTIFF
            out_dir = os.path.dirname(outfile)
            if out_dir and not os.path.exists(out_dir):
                os.makedirs(out_dir)

            driver = gdal.GetDriverByName('GTiff')
            if arr.ndim == 2:
                dst_ds = driver.Create(outfile, mask_width, mask_height, 1, gdal_dtype)
                dst_ds.SetGeoTransform(mask_gt)
                dst_ds.SetProjection(mask_proj)
                dst_band = dst_ds.GetRasterBand(1)
                dst_band.WriteArray(arr)
                dst_band.SetNoDataValue(nodata_val)
            else:
                # Multi-layer
                layers = arr.shape[2]
                dst_ds = driver.Create(outfile, mask_width, mask_height, layers, gdal_dtype)
                dst_ds.SetGeoTransform(mask_gt)
                dst_ds.SetProjection(mask_proj)
                for lyr in range(layers):
                    dst_band = dst_ds.GetRasterBand(lyr + 1)
                    dst_band.WriteArray(arr[:, :, lyr])
                    dst_band.SetNoDataValue(nodata_val)
            dst_ds = None
            print('mask_rasterio (Python): Written %s' % outfile)

        elif is_gridfs_output:
            # Read input (file or GridFS)
            if is_gridfs_input:
                in_arr, in_nodata, in_dtype = _read_gridfs_raster(
                    gfs, infile, mask_arr, mask_nodata, include_nodata)
                in_gt = mask_gt
                in_proj = mask_proj
                in_width = mask_width
                in_height = mask_height
                if in_arr.ndim == 3:
                    in_arr = in_arr[:, :, 0]  # Use first layer for reclassification input
            else:
                in_ds = gdal.Open(infile)
                if in_ds is None:
                    raise RuntimeError('Cannot open input raster: %s' % infile)

                in_arr = in_ds.GetRasterBand(1).ReadAsArray()
                in_nodata = in_ds.GetRasterBand(1).GetNoDataValue()
                in_gt = in_ds.GetGeoTransform()
                in_proj = in_ds.GetProjection()
                in_width = in_ds.RasterXSize
                in_height = in_ds.RasterYSize

                # Resample to mask extent if needed
                if in_width != mask_width or in_height != mask_height or in_gt != mask_gt:
                    out_ds = gdal.Warp('', infile, format='MEM',
                                       dstSRS=mask_proj,
                                       outputBounds=(xmin, ymin, xmax, ymax),
                                       width=mask_width,
                                       height=mask_height,
                                       resampleAlg=gdal.GRA_NearestNeighbour,
                                       outputType=gdal_dtype,
                                       dstNodata=default_val)
                    if out_ds is None:
                        raise RuntimeError('gdal.Warp failed for %s' % infile)
                    in_arr = out_ds.GetRasterBand(1).ReadAsArray()
                    in_nodata = out_ds.GetRasterBand(1).GetNoDataValue()

            # Apply mask
            if mask_nodata is not None and mask_arr is not None:
                in_arr[np.isclose(mask_arr, mask_nodata)] = default_val

            # Apply reclassification if present
            reclass_map = _parse_reclass(reclass_str)
            if reclass_map:
                n_layers = len(next(iter(reclass_map.values())))
                out_arr = np.full((mask_height, mask_width, n_layers), default_val, dtype=np_dtype)
                for origin_key, new_vals in reclass_map.items():
                    match = np.isclose(in_arr, float(origin_key))
                    for lyr, val in enumerate(new_vals):
                        out_arr[:, :, lyr][match] = val
            else:
                out_arr = in_arr.astype(np_dtype)
                n_layers = 1

            # Write full raster as 0_ prefix
            out_name = os.path.splitext(os.path.basename(outfile))[0]
            full_name = '0_' + out_name.upper()
            _write_gridfs_raster(gfs, full_name, out_arr, mask_arr, mask_nodata,
                                 mask_gt, mask_proj, include_nodata, nodata_val,
                                 out_datatype if out_datatype else 'FLOAT')
            print('mask_rasterio (Python): Written GridFS %s' % full_name)

            # Write subsets for each unique subbasin ID
            if mask_nodata is not None:
                valid_mask = ~np.isclose(mask_arr, mask_nodata)
            else:
                valid_mask = np.ones(mask_arr.shape, dtype=bool)

            unique_ids = np.unique(mask_arr[valid_mask])
            for subid in unique_ids:
                subid_int = int(subid)
                sub_mask = np.isclose(mask_arr, float(subid))
                rows, cols = np.where(sub_mask)
                if len(rows) == 0:
                    continue
                min_row, max_row = rows.min(), rows.max()
                min_col, max_col = cols.min(), cols.max()
                sub_nrows = max_row - min_row + 1
                sub_ncols = max_col - min_col + 1

                # Extract subset data
                if out_arr.ndim == 2:
                    sub_arr = out_arr[min_row:max_row + 1, min_col:max_col + 1].copy()
                    # Set cells outside this subid to nodata
                    sub_mask_local = sub_mask[min_row:max_row + 1, min_col:max_col + 1]
                    sub_arr[~sub_mask_local] = nodata_val
                else:
                    sub_arr = out_arr[min_row:max_row + 1, min_col:max_col + 1, :].copy()
                    sub_mask_local = sub_mask[min_row:max_row + 1, min_col:max_col + 1]
                    for lyr in range(out_arr.shape[2]):
                        sub_arr[:, :, lyr][~sub_mask_local] = nodata_val

                # Compute subset geotransform
                sub_gt = list(mask_gt)
                sub_gt[0] = mask_gt[0] + min_col * mask_gt[1]
                sub_gt[3] = mask_gt[3] + min_row * mask_gt[5]

                sub_name = '%d_%s' % (subid_int, out_name.upper())
                _write_gridfs_raster(gfs, sub_name, sub_arr, sub_mask_local,
                                     nodata_val, tuple(sub_gt), mask_proj,
                                     include_nodata, nodata_val,
                                     out_datatype if out_datatype else 'FLOAT',
                                     valid_mask=sub_mask_local)
                print('mask_rasterio (Python): Written GridFS %s' % sub_name)

        else:
            # File-based MASK mode (original logic)
            out_ds = gdal.Warp('', infile, format='MEM',
                               dstSRS=mask_proj,
                               outputBounds=(xmin, ymin, xmax, ymax),
                               width=mask_width,
                               height=mask_height,
                               resampleAlg=gdal.GRA_NearestNeighbour,
                               outputType=gdal_dtype,
                               dstNodata=default_val)
            if out_ds is None:
                raise RuntimeError('gdal.Warp failed for %s' % infile)

            arr = out_ds.GetRasterBand(1).ReadAsArray()

            # Apply mask: where mask is nodata, set to the appropriate value.
            if mask_nodata is not None and mask_arr is not None:
                if include_nodata:
                    arr[np.isclose(mask_arr, mask_nodata)] = nodata_val
                else:
                    arr[np.isclose(mask_arr, mask_nodata)] = default_val

            # Write output raster
            out_dir = os.path.dirname(outfile)
            if out_dir and not os.path.exists(out_dir):
                os.makedirs(out_dir)

            driver = gdal.GetDriverByName('GTiff')
            dst_ds = driver.Create(outfile, mask_width, mask_height, 1, gdal_dtype)
            dst_ds.SetGeoTransform(mask_gt)
            dst_ds.SetProjection(mask_proj)
            dst_band = dst_ds.GetRasterBand(1)
            dst_band.WriteArray(arr)
            dst_band.SetNoDataValue(nodata_val)
            dst_ds = None  # Flush and close

            print('mask_rasterio (Python): Written %s' % outfile)


def _call_cpp_mask_rasterio(bin_dir, parsed_inout, mongoargs, maskfile,
                            cfgfile, include_nodata, mode):
    """Call the original C++ mask_rasterio binary."""
    commands = ['"%s/mask_rasterio"' % bin_dir]
    if mode.upper() not in ['MASK', 'DEC', 'COM', 'MASKDEC']:
        mode = 'MASK'
    commands += ['-mode', mode]
    usemongo = False
    if mongoargs is not None and type(mongoargs) is list and len(mongoargs) >= 4:
        usemongo = True
        commands += ['-mongo']
        commands += [i if is_string(i) else repr(i) for i in mongoargs]
    if maskfile is not None:
        if FileClass.is_file_exists(maskfile):
            commands += ['-mask', 'SFILE', maskfile]
        elif usemongo:
            commands += ['-mask', 'GFS', maskfile]
    commands += ['-include_nodata', '1' if include_nodata else '0']

    if cfgfile is not None:
        commands += ['-configfile', cfgfile]
        UtilClass.run_command(commands)
    else:
        for curargs in parsed_inout:
            curcommands = commands[:]
            for ck, cv in curargs.items():
                curcommands.append(ck)
                curcommands.append(cv)
            UtilClass.run_command(curcommands)


def mask_rasterio(bin_dir, inoutcfg,
                  mongoargs=None, maskfile=None, cfgfile=None,
                  include_nodata=True, mode='MASK'):
    """Call mask_rasterio program (cpp version) to perform input/output of raster

    For mode='MASK' with file-based inputs, a pure Python implementation using GDAL
    is used. Other modes or MongoDB-based inputs fall back to the original C++ binary.
    """
    if maskfile is None:
        raise ValueError('maskfile must be provided for mask_rasterio')

    # Parse inoutcfg and decide whether we can use the Python implementation.
    can_use_python = True
    parsed_inout = list()
    for inout in inoutcfg:
        item_count = len(inout)
        inidx = 0
        outidx = 1 if item_count >= 2 else -1
        dvidx = 2 if item_count >= 3 else -1
        nodataidx = 3 if item_count >= 4 else -1
        outtypeidx = 4 if item_count >= 5 else -1
        reclsidx = 5 if item_count >= 6 else -1

        cur_dict = dict()
        if type(inout[inidx]) is list:
            cur_dict['-in'] = ','.join(inout[inidx])
            can_use_python = False
        elif isinstance(inout[inidx], string_types) and inout[inidx] != '':
            cur_dict['-in'] = inout[inidx]
        if outidx > 0 and inout[outidx] != '':
            cur_dict['-out'] = inout[outidx]
        if dvidx > 0:
            cur_dict['-default'] = repr(inout[dvidx])
        if nodataidx > 0:
            cur_dict['-nodata'] = repr(inout[nodataidx])
        if outtypeidx > 0:
            cur_dict['-outdatatype'] = inout[outtypeidx]
        if reclsidx > 0:
            cur_dict['-reclass'] = inout[reclsidx]
        parsed_inout.append(cur_dict)

    # Determine if we can use Python implementation
    mode_upper = mode.upper()
    has_mongo = (mongoargs is not None and isinstance(mongoargs, list) and len(mongoargs) >= 4)
    has_reclass = any('-reclass' in d and d['-reclass'] for d in parsed_inout)

    if mode_upper not in ['MASK', 'MASKDEC']:
        can_use_python = False
    if has_reclass and not (mode_upper == 'MASKDEC' and has_mongo):
        can_use_python = False
    if mode_upper == 'MASKDEC' and not has_mongo:
        can_use_python = False
    if maskfile is not None and not os.path.exists(maskfile):
        can_use_python = False

    # Always write the config file if requested (useful for logging/debugging).
    if cfgfile is not None:
        with open(cfgfile, 'w', encoding='utf-8') as f:
            for dic in parsed_inout:
                f.write('%s;%s;%s;%s;%s;%s\n' % (dic['-in'],
                                                 dic['-out'] if '-out' in dic else '',
                                                 dic['-default'] if '-default' in dic else '',
                                                 dic['-nodata'] if '-nodata' in dic else '',
                                                 dic['-outdatatype'] if '-outdatatype' in dic else '',
                                                 dic['-reclass'] if '-reclass' in dic else ''))

    if can_use_python:
        print('mask_rasterio: Using pure Python implementation (GDAL)')
        _mask_rasterio_python(maskfile, parsed_inout, mongoargs=mongoargs,
                              include_nodata=include_nodata, mode=mode)
    else:
        print('mask_rasterio: Falling back to C++ binary')
        _call_cpp_mask_rasterio(bin_dir, parsed_inout, mongoargs, maskfile,
                                cfgfile, include_nodata, mode)
