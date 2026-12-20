# Scanfit til Home Assistant (uofficiel)

Henter din seneste vejning fra Scanfits sky og viser den som sensorer i Home Assistant.
Integrationen er ikke lavet af eller godkendt af Scanfit og kan holde op med at virke, hvis Scanfit ændrer deres system.

## Installation

1. Kopiér mappen `custom_components/scanfit` til `config/custom_components/` på din Home Assistant.
2. Genstart Home Assistant.
3. Gå til **Indstillinger → Enheder & tjenester → Tilføj integration**, vælg **Scanfit**, og log ind med din Scanfit-e-mail og adgangskode.

Login virker kun med e-mail og adgangskode, ikke med "Log ind med Google".

## Sensorer

Slået til som standard: vægt, fedtprocent, muskelprocent, vandprocent, visceralt fedt, BMI, BMR, kropsalder, knoglemasse, skeletmuskelmasse, kropsscore og tidspunkt for seneste vejning.

Flere målinger er slået fra og kan slås til under enheden. Data hentes hvert 15. minut.

## Godt at vide

- Måler vægten ikke kropssammensætning ved en vejning, står fx fedtprocent som "ukendt", indtil næste fulde måling.
- Enhederne på nogle af de sjældnere målinger er et bedste gæt.
- Din e-mail og adgangskode gemmes i din egen Home Assistant og sendes kun til Scanfits login (Google Firebase).
