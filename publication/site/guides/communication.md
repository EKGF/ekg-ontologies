---
title: Communication
parent: Illustrated guides
nav_order: 15
permalink: /guides/communication/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:communication
---
# Who received the update, and where?

A newsletter editor has a subscriber, a delivery address and a report from the
mail provider. Each answers a different question. The model keeps the
recipient, membership and delivery attempt separate.

![The recipient represents a person and has an email endpoint. The address belongs to the endpoint. A newsletter membership links a particular recipient to a collection. Consent evidence can refer to that membership.](../figures/communication-overview.svg)

## How can one recipient have several addresses?

An email endpoint records a channel and an address. A subscriber can have a
second endpoint. An address alone cannot tell us which collection the
subscriber joined or which endpoint a particular mailing used.

## Which subscription are we discussing?

Use a membership record to describe participation in one list. It can also
identify the endpoint when the subscription is address-specific. A withdrawal
refers to a consent record. A membership status alone cannot decide whether a
communication should be sent.

## What did the provider report?

An attempt identifies its recipient and the endpoint used. A provider can
report several events over time. Follow the event to its status to distinguish
a delivery report from evidence about the subscription.

![The attempt used an email endpoint. A delivery event records the provider’s reported status for that attempt.](../figures/communication-delivery.svg)

## Explore further

See [how a persona describes a role](persona.md). A communication recipient can also represent a mailbox, organization or service.

[Read the Communication Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-communication/) · [All illustrated guides](index.md)
