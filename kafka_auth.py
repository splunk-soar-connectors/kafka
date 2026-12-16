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
import kafka_consts as consts


def build_sasl_config(config):
    mechanism = config.get("sasl_mechanism")
    if config.get("use_kerberos", False):
        if mechanism:
            raise ValueError(consts.KAFKA_ERROR_MULTIPLE_AUTH)
        return {"sasl_mechanism": "GSSAPI"}

    if not mechanism:
        return {}

    if mechanism not in consts.KAFKA_SCRAM_MECHANISMS:
        raise ValueError(consts.KAFKA_ERROR_SASL_MECHANISM.format(mechanism))

    username = config.get("sasl_username")
    password = config.get("sasl_password")
    if not username or not password:
        raise ValueError(consts.KAFKA_ERROR_SASL_CREDENTIALS)

    return {
        "sasl_mechanism": mechanism,
        "sasl_plain_username": username,
        "sasl_plain_password": password,
    }
