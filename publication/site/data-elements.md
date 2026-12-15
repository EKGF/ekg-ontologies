---
title: Understanding data elements
nav_order: 3
permalink: /data-elements/
grapharch:
  subject: urn:ekgf-ontologies:website:data-elements
---
# Understanding data elements

A service agent asks for a **Customer ID**. The developer calls it
`customer_id`. How do they know they mean the same thing?

## What does it mean?

Start with the question the agent needs to answer. **Which customer are we
talking about?** In this example, the agent and the developer agree that
both names identify the same customer in the same system. They can share
one **data element**, the customer identifier.

![The customer identifier has three manifestations. Customer ID is a business term, customer_id is a Python variable and $m is a template placeholder.](figures/manifestations.svg)

Each way of expressing that meaning is a **manifestation**. A short label
on a form can be just as useful as a name in code. Conversely, if another
team uses “Customer ID” to identify a billing account, the matching label
alone is a poor reason to reuse the data element.

## What can a code scanner tell us?

Suppose a code scanner follows the value of the **Customer ID** field
from a form into this line of Python in `customers.py`.

```python
customer_id = form["Customer ID"]
```

That connection lets the scanner identify the Python variable `customer_id` as
another **technical manifestation** of the same data element. The scanner also
records a **sighting** of that variable on line 42.

![The customer identifier has a Python manifestation, customer_id. The scanner sighting on line 42 points to that variable and to customers.py.](figures/code-scanner.svg)

The name belongs to the manifestation. The file and line describe the
sighting. If the scanner finds the same variable again on line 58, it can
record a second sighting and reuse the manifestation.

## What if the same placeholder appears in two files?

Two query templates use `$m` for the customer identifier. Both use Python’s
`string.Template` syntax. We can describe the placeholder once and record
a separate sighting in each file.

![Two sightings, in find-customer.rq.template and update-customer.rq.template, point to the same $m placeholder.](figures/sightings.svg)

Read the arrows from the files upwards. Each sighting is a
`ManifestationOccurrence`. Its `occurrenceOf` link identifies the
manifestation. Its `foundIn` links identify the template and implementation.
If the placeholder changes in just one template, we know which file to check.

## Who needs to supply it?

Seeing a placeholder tells us where a story uses the identifier. To find out
whether the caller must supply it, look at the story’s declared **input**.

![Find customer and Update customer each own an input pointing to the same customer identifier. The first requires it and the second treats it as optional by default.](figures/story-inputs.svg)

In this example, **Find customer** marks its input as mandatory.
**Update customer** leaves the flag unset, so the service treats that input
as optional. Each story can change its requirement independently. The
customer identifier keeps the same meaning.

## Explore the model

The [EKG/Method guide](https://ekgf.org/method/concept/concept/) explains how to
capture business language in a use case. The [worked story
example](https://github.com/EKGF/ekg-ontologies/blob/main/docs/story-data-element-usages.md)
gives the Turtle for both inputs and sightings. Open **Ontology family** and
select **Data Element Ontology** for the formal definitions.

[See how a story uses data elements](guides/story.md) · [All illustrated guides](guides/index.md)
