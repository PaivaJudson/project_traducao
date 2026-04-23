# Stub que satisfaz o import do whisper sem instalar numba real.
# As funções de timing rodam em Python puro (ligeiramente mais lentas, mas funcionam).

float32 = float
float64 = float
int32 = int
int64 = int
boolean = bool


def jit(*args, **kwargs):
    """Decorator no-op: retorna a função original sem compilação JIT."""
    if len(args) == 1 and callable(args[0]):
        return args[0]
    def decorator(func):
        return func
    return decorator


def njit(*args, **kwargs):
    return jit(*args, **kwargs)


def prange(n):
    return range(n)
