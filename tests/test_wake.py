"""Exercise deployed handler code with simulated EC2 state transitions, offline."""
import importlib
import json
import os
import unittest
from unittest.mock import Mock, patch


class WakeTests(unittest.TestCase):
    def test_queued_job_during_shutdown(self):
        with patch("boto3.client"), patch("boto3.resource"):
            submit = importlib.import_module("lambda.submit_batch.handler")
            query = importlib.import_module("lambda.get_jobs.handler")
        ec2 = Mock()
        ec2.describe_instances.side_effect = [
            {"Reservations": [{"Instances": [{"State": {"Name": state}}]}]}
            for state in ("stopping", "stopping", "stopped", "pending", "running")
        ]
        table = Mock()
        table.query.return_value = {"Items": [{"batchId": "test", "jobId": "one", "status": "QUEUED"}]}
        env = dict(BUCKET_NAME="example", QUEUE_URL="queue", TABLE_NAME="test", EC2_WORKER_ID="i-test")
        with patch.dict(os.environ, env), patch.object(submit, "ec2", ec2), \
                patch.object(query, "ec2", ec2), patch.object(query, "dynamodb") as db:
            db.Table.return_value = table
            self.assertEqual(submit._ensure_worker_started("i-test"), "stopping")
            ec2.start_instances.assert_not_called()
            event = {"httpMethod": "GET", "queryStringParameters": {"batchId": "test"}}
            for state in ("stopping", "starting_from_stopped", "pending", "running"):
                response = query.lambda_handler(event, None)
                self.assertEqual(response["statusCode"], 200)
                self.assertEqual(json.loads(response["body"])["workerState"], state)
                if state == "stopping":
                    ec2.start_instances.assert_not_called()
                else:
                    ec2.start_instances.assert_called_once_with(InstanceIds=["i-test"])
