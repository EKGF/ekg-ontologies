"""EKGIDs for test data: UUID URNs of version 7 in lower case."""

import hashlib

from rdflib import URIRef


def ekgid(name):
    """The same valid EKGID for the same name, so that a test can name what it describes.

    A real EKGID is created once, from the time and random bits, and is never calculated
    from a name. Only test data does that, to stay readable and repeatable.
    """
    digest = hashlib.sha256(name.encode()).hexdigest()
    return URIRef(f"urn:uuid:01942b6e-7c1a-7{digest[:3]}-8{digest[3:6]}-{digest[6:18]}")


class Ekgids:
    """`ID.loanApproval` is the EKGID of the test thing called loanApproval."""

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return ekgid(name)

    def __getitem__(self, name):
        return ekgid(name)


ID = Ekgids()
