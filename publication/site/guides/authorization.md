---
title: Authorization
parent: Illustrated guides
nav_order: 10
permalink: /guides/authorization/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:authorization
---
# How does a rule connect a group to a persona?

A case review team wants to describe which organizational groups participate
in rules for particular personas. Keep the group, the rule and the persona
separately identifiable.

![One illustrative rule relates the Review team group to the Case reviewer persona. Separate rules for the East and West teams both refer to the Case reviewer persona.](../figures/authorization-overview.svg)

## What does one rule say?

The rule is the starting point for both arrows. `hasGroup` identifies the
participating group. `hasPersona` identifies the role in the work. The rule
alone cannot tell you which individual signed in or whether a request should
succeed.

## Can different groups relate to the same persona?

A second region can have its own group and rule while reusing the persona.
Starting at the persona, trace the two incoming links to list the rules that
concern reviewers. Effective permissions require a separate decision.

## Explore further

See [how personas carry responsibilities](persona.md) and [who plays a story](story.md).

[Read the Authorization Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-authorization/) · [All illustrated guides](index.md)
