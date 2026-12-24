"""Load the public RbSnBr3 SCAPS-1D dataset (Ghosh, 2025, Zenodo) into tidy tables.

Source: Ghosh, A. (2025). All Data for RbSnBr3 [Dataset]. Zenodo.
https://doi.org/10.5281/zenodo.17045881 (CC BY 4.0)

Expected files in data/raw/:
    Figure 15.xlsx      temperature sweep, Devices I-IV, 270-360 K
    Figure 17,18.xlsx   one-at-a-time parameter sweeps for the optimized device
"""
from pathlib import Path

import openpyxl
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
METRICS = ["Voc_V", "Jsc_mA_cm2", "FF_pct", "PCE_pct"]
DEVICES = {
    "I": "ITO/SnS2/RbSnBr3",
    "II": "ITO/CdS/RbSnBr3",
    "III": "ITO/C60/RbSnBr3",
    "IV": "ITO/WS2/RbSnBr3",
}


def _rows(path, sheet=None):
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    return [r for r in ws.iter_rows(values_only=True) if any(v is not None for v in r)]


def load_device_temperature():
    """Figure 15: four 5-column blocks (T, Voc, Jsc, FF, PCE), one per device."""
    rows = _rows(RAW / "Figure 15.xlsx")[1:]
    records = []
    for r in rows:
        temp = r[0]
        for i, dev in enumerate(DEVICES):
            start = 1 + 5 * i
            voc, jsc, ff, pce = r[start:start + 4]
            records.append(dict(device=dev, T_K=temp, Voc_V=voc,
                                Jsc_mA_cm2=jsc, FF_pct=ff, PCE_pct=pce))
    return pd.DataFrame(records)


def load_sweeps():
    """Figure 17,18: one sheet per swept parameter. Returns a long table."""
    wb = openpyxl.load_workbook(RAW / "Figure 17,18.xlsx", data_only=True, read_only=True)
    frames = []
    for ws in wb.worksheets:
        rows = [r for r in ws.iter_rows(values_only=True) if any(v is not None for v in r)]
        body = rows[1:]
        # 'left contact' has an extra index column before the parameter value
        offset = 1 if ws.title.strip().lower() == "left contact" else 0
        df = pd.DataFrame(
            [r[offset:offset + 5] for r in body],
            columns=["value", "PCE_pct", "Voc_V", "Jsc_mA_cm2", "FF_pct"],
        )
        df.insert(0, "parameter", ws.title.strip())
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    print(load_device_temperature().head())
    print(load_sweeps().groupby("parameter").size())
