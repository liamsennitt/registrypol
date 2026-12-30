from unittest import TestCase

from registrypol.policy import RegistryPolicy
from registrypol.values import RegistryValue


class TestRegistryPolicy(TestCase):
    def test_valid_values(self):
        policy = RegistryPolicy(values=[])
        self.assertEqual(policy.values, [])

    def test_invalid_values_type(self):
        with self.assertRaises(TypeError):
            RegistryPolicy(values=None)

    def test_valid_values_element(self):
        value = RegistryValue(key='', value='', type=1, size=1, data=b'\x00')
        policy = RegistryPolicy(values=[value])
        self.assertIsInstance(policy, RegistryPolicy)

    def test_invalid_rule_collections_element_type(self):
        with self.assertRaises(TypeError):
            RegistryPolicy(values=[None])

    def test_multi_string_with_embedded_brackets(self):
        data = '{"items": [1, 2]}\0next\0\0'.encode('utf-16-le')
        first = RegistryValue(key='Key', value='List', type='REG_MULTI_SZ', size=len(data), data=data)
        second = RegistryValue(key='Key', value='Other', type='REG_NONE', size=0, data=b'')
        raw = RegistryPolicy(values=[first, second]).to_bytes()

        policy = RegistryPolicy.from_bytes(raw)

        self.assertEqual([v.data for v in policy.values], [data, b''])
        self.assertEqual(policy.to_bytes(), raw)

    def test_binary_data_with_newline_and_delimiters(self):
        # A size of 59 also puts a UTF-16 semicolon in the size field.
        data = b'\n]\x00[\x00;\x00'.ljust(59, b'\x00')
        value = RegistryValue(key='Key', value='Binary', type='REG_BINARY', size=len(data), data=data)
        raw = RegistryPolicy(values=[value]).to_bytes()

        self.assertEqual(RegistryPolicy.from_bytes(raw).to_bytes(), raw)

    def test_truncated_data_with_embedded_closing_bracket(self):
        value = RegistryValue(key='Key', value='Short', type='REG_BINARY', size=4, data=b']\x00ab')
        raw = RegistryPolicy(values=[value]).to_bytes()

        with self.assertRaises(ValueError):
            RegistryPolicy.from_bytes(raw[:-4])
