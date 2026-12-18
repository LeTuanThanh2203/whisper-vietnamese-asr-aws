"""Regression checks for the EC2 worker. No AWS account or model weights required."""
import unittest
from unittest.mock import Mock, patch

from worker import worker


class WorkerTests(unittest.TestCase):
    def test_real_pyav_decode(self):
        worker.check_audio_decoder()

    def test_failed_decoder_prevents_model_check_success(self):
        with patch.object(worker, "decode_audio", side_effect=TypeError("metadata_errors")), \
                patch.object(worker, "load_model") as load, \
                patch("sys.argv", ["worker.py", "--check-models"]):
            with self.assertRaisesRegex(TypeError, "metadata_errors"):
                worker.main()
            load.assert_not_called()

    def test_shutdown_requires_three_empty_counters(self):
        for busy in [None, *worker.QUEUE_COUNTS]:
            with self.subTest(busy=busy):
                service = worker.Worker.__new__(worker.Worker)
                service.auto_stop = True
                service.queue = "queue"
                service.sqs = Mock()
                service.sqs.receive_message.side_effect = [{}, StopIteration]
                service.sqs.get_queue_attributes.return_value = {
                    "Attributes": {key: str(int(key == busy)) for key in worker.QUEUE_COUNTS}
                }
                with patch.object(worker, "stop_instance") as stop, \
                        patch.object(worker, "time") as clock:
                    clock.monotonic.side_effect = [0, 180, 181]
                    if busy:
                        with self.assertRaises(StopIteration):
                            service.run()
                        stop.assert_not_called()
                    else:
                        service.run()
                        stop.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
