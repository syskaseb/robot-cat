"""Exercise Waveshare's STS ping using a local SDK zip and an in-memory port."""
import argparse
import hashlib
from pathlib import Path
import sys
from types import ModuleType
from unittest.mock import Mock, patch

ARCHIVE_SHA256 = "c32e645938cc1c278f407944ee67eea6780cbd6d3527d0fc398274c24e42972c"


def check_ping(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("This test expects the documented Waveshare SDK archive.")
    sdk_path = str(archive.resolve()) + "/STServo_Python/stservo-env"
    with patch.object(sys, "path", [sdk_path, *sys.path]), patch.dict(
        sys.modules, {"serial": ModuleType("serial")}
    ):
        import STservo_sdk as sdk

        port = Mock(spec_set=["is_using", "clearPort", "writePort", "readPort",
                              "setPacketTimeout", "isPacketTimeout"])
        port.is_using = False
        port.writePort.side_effect = len
        handler = sdk.sts(port)

        # Synthetic parsed responses at the receive boundary. Outgoing frames
        # are encoded by the manufacturer's unmodified transmit path.
        def reply():
            port.is_using = False
            parsed = [0] * (sdk.PKT_PARAMETER0 + 2)
            parsed[sdk.PKT_ID] = 1
            parsed[sdk.PKT_PARAMETER0] = 42
            return parsed, sdk.COMM_SUCCESS

        with patch.object(handler, "rxPacket", side_effect=reply):
            model, result, error = handler.ping(1)
        if (model, result, error) != (42, sdk.COMM_SUCCESS, 0):
            raise AssertionError("Unexpected mock identity response")

        def requests():
            return [(frame[sdk.PKT_ID], frame[sdk.PKT_INSTRUCTION],
                     frame[sdk.PKT_PARAMETER0:-1])
                    for ((frame,), _) in port.writePort.call_args_list]

        ping = (1, sdk.INST_PING, [])
        read_model = (1, sdk.INST_READ, [sdk.STS_MODEL_L, 2])
        if requests() != [ping, read_model]:
            raise AssertionError(f"Unexpected requests: {requests()}")

        port.writePort.reset_mock()
        port.readPort.return_value = []
        port.isPacketTimeout.return_value = True
        _, result, _ = handler.ping(1)
        if result != sdk.COMM_RX_TIMEOUT or requests() != [ping]:
            raise AssertionError("Missing reply must stop identification")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Local STServo_Python.zip")
    check_ping(parser.parse_args().archive)
    print("Mock OK: ID 1, PING + READ model; timeout: PING only. No hardware I/O.")
