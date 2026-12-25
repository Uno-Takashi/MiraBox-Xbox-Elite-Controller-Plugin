"""The Windows Configuration Manager functions the plugin may call (contracts/controller.md): reads only.

They return what Windows already knows about a device. No handle to the controller is opened and nothing is sent to it.
"""

from __future__ import annotations

import ctypes
import uuid
from ctypes import wintypes
from typing import Any

from ...application.ports import ReadFailed

SUCCESS = 0x00
BUFFER_SMALL = 0x1A
BY_ENUMERATOR_PRESENT = 0x001 | 0x100  # CM_GETIDLIST_FILTER_ENUMERATOR | CM_GETIDLIST_FILTER_PRESENT
ATTEMPTS = 5  # the list can grow between asking for its size and reading it
BUFFER = 512


class PropertyKey(ctypes.Structure):
    _fields_ = [("fmtid", ctypes.c_ubyte * 16), ("pid", wintypes.ULONG)]

    @classmethod
    def of(cls, fmtid: str, pid: int) -> PropertyKey:
        return cls((ctypes.c_ubyte * 16)(*uuid.UUID(fmtid).bytes_le), pid)


class CfgMgr:
    def __init__(self, dll: Any = None):
        self._dll = dll if dll is not None else ctypes.WinDLL("cfgmgr32")
        ulong_ref = ctypes.POINTER(wintypes.ULONG)
        signatures = {
            "CM_Get_Device_ID_List_SizeW": (ulong_ref, wintypes.LPCWSTR, wintypes.ULONG),
            "CM_Get_Device_ID_ListW": (wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.ULONG, wintypes.ULONG),
            "CM_Locate_DevNodeW": (ctypes.POINTER(wintypes.DWORD), wintypes.LPCWSTR, wintypes.ULONG),
            "CM_Get_DevNode_PropertyW": (
                wintypes.DWORD,
                ctypes.POINTER(PropertyKey),
                ulong_ref,
                ctypes.c_void_p,
                ulong_ref,
                wintypes.ULONG,
            ),
        }
        for name, arguments in signatures.items():
            function = getattr(self._dll, name)
            function.argtypes, function.restype = arguments, wintypes.DWORD

    def ids(self, enumerator: str) -> list[str]:
        """The instance ids of the present devices of one enumerator."""
        result = SUCCESS
        for _ in range(ATTEMPTS):
            size = wintypes.ULONG()
            result = self._dll.CM_Get_Device_ID_List_SizeW(ctypes.byref(size), enumerator, BY_ENUMERATOR_PRESENT)
            if result != SUCCESS:
                break
            length = max(size.value, 1)
            text = ctypes.create_unicode_buffer(length)
            result = self._dll.CM_Get_Device_ID_ListW(enumerator, text, length, BY_ENUMERATOR_PRESENT)
            if result == SUCCESS:
                return [i for i in text[:].split("\0") if i]
            if result != BUFFER_SMALL:
                break
        raise ReadFailed(f"cfgmgr32 error {result:#04x}")

    def node(self, instance: str) -> int | None:
        """The device's node, or None when it is gone."""
        node = wintypes.DWORD()
        if self._dll.CM_Locate_DevNodeW(ctypes.byref(node), instance, 0) != SUCCESS:
            return None
        return node.value

    def value(self, node: int, key: PropertyKey, kind: int) -> bytes | None:
        """A property's bytes, or None when it is absent or not of the expected kind."""
        found, size, data = wintypes.ULONG(), wintypes.ULONG(BUFFER), (ctypes.c_ubyte * BUFFER)()
        result = self._dll.CM_Get_DevNode_PropertyW(
            node, ctypes.byref(key), ctypes.byref(found), data, ctypes.byref(size), 0
        )
        if result != SUCCESS or found.value != kind:
            return None
        return bytes(data[: size.value])
