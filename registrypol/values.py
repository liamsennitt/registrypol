class RegistryValue():
    _types = {
        'REG_NONE': 0,
        'REG_SZ': 1,
        'REG_EXPAND_SZ': 2,
        'REG_BINARY': 3,
        'REG_DWORD': 4,
        'REG_DWORD_LITTLE_ENDIAN': 4,
        'REG_DWORD_BIG_ENDIAN': 5,
        'REG_LINK': 6,
        'REG_MULTI_SZ': 7,
        'REG_QWORD': 11,
        'REG_QWORD_LITTLE_ENDIAN': 11
    }

    def __init__(self, *, key, value, type, size, data):
        self.key = key
        self.value = value
        self.type = type
        self.size = size
        self.data = data

    @property
    def key(self):
        return self._key

    @key.setter
    def key(self, key):
        if isinstance(key, str):
            self._key = key
        else:
            raise TypeError(f'invalid type for key: {type(key)}')

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        if isinstance(value, str):
            self._value = value
        else:
            raise TypeError(f'invalid type for value: {type(value)}')

    @property
    def type(self):
        return self._type

    @type.setter
    def type(self, type):
        if isinstance(type, int):
            self._type = type
        elif isinstance(type, str):
            if type in self._types:
                self._type = self._types[type]
            else:
                raise ValueError(f'invalid value for type: {type(type)}')
        else:
            raise TypeError(f'invalid type for type: {type(type)}')

    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, size):
        if isinstance(size, int):
            self._size = size
        else:
            raise TypeError(f'invalid type for size: {type(size)}')

    @property
    def data(self):
        return self._data

    @data.setter
    def data(self, data):
        if isinstance(data, bytes):
            self._data = data
        else:
            raise TypeError(f'invalid type for data: {type(data)}')

    @classmethod
    def from_bytes(cls, input_bytes):
        value, _ = cls._read_from(bytes(input_bytes), 0)
        return value

    @classmethod
    def _read_from(cls, raw, offset):
        if raw[offset:offset + 2] != b'[\x00':
            raise ValueError('expected opening bracket')
        offset += 2

        def read_string():
            nonlocal offset
            start = offset
            while raw[offset:offset + 2] != b';\x00':
                if offset >= len(raw):
                    raise ValueError('unterminated registry string')
                offset += 2
            text = raw[start:offset].decode('utf-16-le')
            offset += 2
            return text

        def read_dword():
            nonlocal offset
            end = offset + 4
            if raw[end:end + 2] != b';\x00':
                raise ValueError('invalid registry type or size field')
            number = int.from_bytes(raw[offset:end], 'little')
            offset = end + 2
            return number

        key = read_string()
        value = read_string()
        kind = read_dword()
        size = read_dword()

        # The payload may contain any bytes, including the closing bracket.
        end = offset + size
        if raw[end:end + 2] != b']\x00':
            raise ValueError('expected closing bracket after registry data')
        return cls(key=key, value=value, type=kind, size=size, data=raw[offset:end]), end + 2

    def to_bytes(self):
        return b'\x5b\x00%b\x3b\x00%b\x3b\x00%b\x3b\x00%b\x3b\x00%b\x5d\x00' % (
            self.key.encode('utf-16-le'),
            self.value.encode('utf-16-le'),
            self.type.to_bytes(4, 'little'),
            self.size.to_bytes(4, 'little'),
            self.data
        )
