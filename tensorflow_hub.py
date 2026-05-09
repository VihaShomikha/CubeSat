class Module:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("TensorFlow Hub is not available in this environment.")


def resolve(handle):
    return handle
