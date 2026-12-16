# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under the
# License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.
#
import secrets
import sys
from pathlib import Path
from unittest import TestCase


sys.path.insert(0, str(Path(__file__).parents[1]))

import kafka_consts as consts
from kafka_auth import build_sasl_config


class TestSaslConfig(TestCase):
    def setUp(self):
        self.config = {"sasl_mechanism": "SCRAM-SHA-512", "sasl_username": "user", "sasl_password": secrets.token_hex(16)}

    def test_scram_credentials(self):
        for mechanism in ("SCRAM-SHA-256", "SCRAM-SHA-512"):
            with self.subTest(mechanism=mechanism):
                args = build_sasl_config({**self.config, "sasl_mechanism": mechanism})
                self.assertEqual(args["sasl_mechanism"], mechanism)
                self.assertEqual(args["sasl_plain_username"], self.config["sasl_username"])
                self.assertEqual(args["sasl_plain_password"], self.config["sasl_password"])

    def test_requires_both_credentials(self):
        for missing in ("sasl_username", "sasl_password"):
            with self.subTest(missing=missing), self.assertRaisesRegex(ValueError, consts.KAFKA_ERROR_SASL_CREDENTIALS):
                build_sasl_config({**self.config, missing: ""})

    def test_rejects_unsupported_mechanism(self):
        with self.assertRaisesRegex(ValueError, "Invalid sasl_mechanism"):
            build_sasl_config({**self.config, "sasl_mechanism": "PLAIN"})

    def test_rejects_kerberos_combination(self):
        with self.assertRaisesRegex(ValueError, consts.KAFKA_ERROR_MULTIPLE_AUTH):
            build_sasl_config({**self.config, "use_kerberos": True})

    def test_preserves_existing_auth_defaults(self):
        self.assertEqual(build_sasl_config({}), {})
        self.assertEqual(build_sasl_config({"use_kerberos": True}), {"sasl_mechanism": "GSSAPI"})
