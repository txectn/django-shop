from accounts.providers.clerk import ClerkProvider
from accounts.providers.test import TestProvider

PROVIDERS = {
    "clerk": ClerkProvider,
    "tests": TestProvider,
}
