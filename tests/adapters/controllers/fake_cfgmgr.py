"""A stand-in for cfgmgr32.dll with invented devices. The addresses are invented too."""

from __future__ import annotations

import uuid

BATTERY = ("104ea319-6ee2-4701-bd47-8ddbf425bbe5", 2)
CONNECTED = ("83da6326-97a6-4088-9453-a1923f573b29", 15)
LAST_CHANGE = ("2bd67d8b-8beb-48d5-87e0-6cda3428040a", 11)
BYTE, BOOLEAN, FILETIME = 0x03, 0x11, 0x10
NO_VALUE, NO_NODE, SMALL = 0x25, 0x0D, 0x1A

PAD_ADDRESS = "0123456789ab"
MOUSE_ADDRESS = "0123456789cd"


def parent(address: str) -> str:
    return f"BTHLE\\Dev_{address}\\8&11111111&0&{address}"


def child(address: str, vid: str = "045e", pid: str = "0b22") -> str:
    service = "{0000180f-0000-1000-8000-00805f9b34fb}"
    return f"BTHLEDevice\\{service}_Dev_VID&02{vid}_PID&{pid}_REV&0513_{address}\\9&22222222&0&0012"


class FakeCfgMgr:
    """The four functions the adapter binds, with the shape ctypes calls them."""

    def __init__(self):
        self.lists = {"BTHLE": [], "BTHLEDEVICE": []}
        self.properties: dict[str, dict[tuple[str, int], tuple[int, bytes]]] = {}
        self.list_error = 0
        self.small = 0  # how often the list grows between the two calls
        self.flags: set[int] = set()
        self._nodes: list[str] = []

        def size(ref, enumerator, flags):
            self.flags.add(flags)
            ref._obj.value = len(self._text(enumerator))
            return self.list_error

        def ids(enumerator, buffer, length, flags):
            if self.small:
                self.small -= 1
                return SMALL
            for i, c in enumerate(self._text(enumerator)):
                buffer[i] = c
            return 0

        def locate(ref, instance, flags):
            if instance not in self.properties:
                return NO_NODE
            self._nodes.append(instance)
            ref._obj.value = len(self._nodes)
            return 0

        def get(node, key, kind, buffer, length, flags):
            k = key._obj
            found = self.properties[self._nodes[getattr(node, "value", node) - 1]].get(
                (str(uuid.UUID(bytes_le=bytes(k.fmtid))), k.pid)
            )
            if found is None:
                return NO_VALUE
            kind._obj.value, data = found
            if len(data) > length._obj.value:
                return SMALL
            length._obj.value = len(data)
            for i, b in enumerate(data):
                buffer[i] = b
            return 0

        self.CM_Get_Device_ID_List_SizeW = size
        self.CM_Get_Device_ID_ListW = ids
        self.CM_Locate_DevNodeW = locate
        self.CM_Get_DevNode_PropertyW = get

    def _text(self, enumerator):
        return "".join(i + "\0" for i in self.lists[enumerator]) + "\0"

    def add(self, address, percent=93, connected=True, last=None, vid="045e", pid="0b22"):
        self.lists["BTHLE"].append(parent(address))
        self.lists["BTHLEDEVICE"].append(child(address, vid, pid))
        values = {CONNECTED: (BOOLEAN, b"\xff" if connected else b"\x00")}
        if percent is not None:
            values[BATTERY] = (BYTE, bytes([percent]))
        if last is not None:
            values[LAST_CHANGE] = (FILETIME, last.to_bytes(8, "little"))
        self.properties[parent(address)] = values
