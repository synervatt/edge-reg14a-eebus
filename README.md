# Edge EEBUS Adapter Bundle

OSGi-Bundle das die [OpenMUC jEEBus](https://www.openmuc.org/eebus/)-Bibliotheken konsumiert und sich als `LimitProvider`-Service in der OSGi-Service-Registry der [Synervatt](https://terabyte-gmbh.de)-Edge-Distribution registriert. Teil der Implementierung des §14a EnWG (Steuerbare Verbrauchseinrichtungen) im deutschen Markt.

## Status

Phase 0 — Scaffold. jEEBus-Integration noch nicht implementiert.

## Lizenz

[AGPL-3.0-only](LICENSE). Siehe [NOTICE](NOTICE) für Markt-Attribution, Architektur-Bezug und Upstream-Strategie.

Copyright (C) 2026 Terabyte GmbH. *Synervatt* ist eine eingetragene Marke der Terabyte GmbH.

## Architektur

Dieses Bundle implementiert das `LimitProvider`-Service-Interface (in `io.synervatt.edge.controller.reg14a.api`, EPL-2.0, nicht Teil dieses Repos) und übersetzt SPINE-Events der jEEBus-Library in OSGi-Service-Calls. Die §14a-Geschäftslogik liegt in einem getrennten Bundle (`io.synervatt.edge.controller.reg14a.m1`, EPL-2.0).

Die Architektur ist im Detail dokumentiert in ADR-EEBUS-003 (privates Repo `synervatt/synervatt-control`).

## Bauen

Phase 0 enthält nur das Bundle-Skeleton, keinen Implementations-Code. Build-Workflow folgt in Phase 2.

## Mitwirken

Bugfixes und Erweiterungen an den jEEBus-Bibliotheken bitte als Upstream-PR direkt bei Fraunhofer ISE einreichen. Issues und PRs zu diesem Adapter-Bundle: hier im Repo.

## Sicherheits-Reports

Sensible Sicherheitsmeldungen bitte per E-Mail an thomas.quien@terabyte-gmbh.de statt als öffentliches Issue.
