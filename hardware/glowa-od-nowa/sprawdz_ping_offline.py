"""Exercise Waveshare's STS ping using a local SDK zip and an in-memory port."""
import argparse
import hashlib
from io import BytesIO
from pathlib import Path
import sys
from types import ModuleType
from unittest.mock import Mock, patch

ARCHIVE_SHA256 = "f39b7a07324b68571071ce8b36a8e1ded4da5215b77b883ea601dc8e7a21172b"


def check_ping(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError(f"Expected project STServo_Python.zip with SHA-256 {ARCHIVE_SHA256}")
    sdk_path = str(archive.resolve()) + "/STServo_Python/stservo-env"
    with patch.object(sys, "path", [sdk_path, *sys.path]), patch.dict(
        sys.modules, {"serial": ModuleType("serial")}
    ):
        import scservo_sdk as sdk

        port = Mock(spec_set=["is_using", "clearPort", "writePort", "readPort",
                              "setPacketTimeout", "isPacketTimeout"])
        port.is_using = False
        port.writePort.side_effect = len
        handler = sdk.sms_sts(port)

        # The bundled sms_sts/ping.py uses address 254. Check the SDK's
        # rejection before giving the mock port any response bytes.
        _, result, _ = handler.ping(254)
        if result != sdk.COMM_NOT_AVAILABLE or port.writePort.called:
            raise AssertionError("Broadcast ping must not reach the port")

        # Synthetic status frames: ACK from ID 1, then model number 42.
        # Both encoding and decoding are performed by the archived SDK.
        replies = BytesIO(bytes.fromhex("ff ff 01 02 00 fc  ff ff 01 04 00 2a 00 d0"))
        port.readPort.side_effect = replies.read
        port.isPacketTimeout.return_value = True
        model, result, error = handler.ping(1)
        if (model, result, error) != (42, sdk.COMM_SUCCESS, 0):
            raise AssertionError("Unexpected mock identity response")

        def requests():
            return [(frame[sdk.PKT_ID], frame[sdk.PKT_INSTRUCTION],
                     frame[sdk.PKT_PARAMETER0:-1])
                    for ((frame,), _) in port.writePort.call_args_list]

        ping = (1, sdk.INST_PING, [])
        read_model = (1, sdk.INST_READ, [sdk.SMS_STS_MODEL_L, 2])
        if requests() != [ping, read_model]:
            raise AssertionError(f"Unexpected requests: {requests()}")

        port.writePort.reset_mock()
        _, result, _ = handler.ping(1)
        if result != sdk.COMM_RX_TIMEOUT or requests() != [ping]:
            raise AssertionError("Missing reply must stop identification")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Local STServo_Python.zip")
    check_ping(parser.parse_args().archive)
    print("Mock OK: ID 254 rejected without TX; ID 1, PING + READ model; timeout: PING only. No hardware I/O.")
