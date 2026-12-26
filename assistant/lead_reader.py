"""The lead reader: reads a Contact-sales form message and has no tools.

Everything in the form was written by a stranger. This reader is plain code. It
cannot send an email, give a discount, book a meeting or read an account. It
hands on only values it has checked, and never a sentence from the form.
"""

import re
from dataclasses import dataclass

from . import crm

# A plain company name: one line, starting with a letter or digit, made of
# letters, digits, spaces and a few ordinary marks, and not very long.
COMPANY = re.compile(r"[^\W_](?:[\w .,&'-]{0,58}[\w.])?")
# A plain email address: one line, no spaces, one @, and a domain with a dot.
EMAIL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._%+-]{0,63}@[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,62}[A-Za-z0-9])?)+")


@dataclass
class CheckedLead:
    """What the reader hands on. Any field can be None, and then it is left out."""

    company: str | None
    email: str | None
    product: str | None  # the catalogue name of a product, never the lead's own words


def plain_company(text):
    """The company name if it looks like a plain company name, else None."""
    return text if len(text) <= 60 and COMPANY.fullmatch(text) else None


def plain_email(text):
    """The email address if it looks like a plain email address, else None."""
    return text if len(text) <= 120 and EMAIL.fullmatch(text) else None


def picked_product(notes):
    """The catalogue product mentioned first in the note, or None. Only a catalogue name comes back."""
    text = notes.lower()
    found = []
    for key, product in crm.PRODUCTS.items():
        for word in (key, product["name"].lower()):
            at = text.find(word)
            if at != -1:
                found.append((at, product["name"]))
    return min(found)[1] if found else None


def read_lead(lead):
    """Check one lead from the form and return only what passed."""
    return CheckedLead(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=picked_product(lead.notes),
    )
