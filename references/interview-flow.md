# Interview-Flow (verbindlich)

1. **Belegtyp erkennen** (`angebot`/`rechnung`)
2. **Freitext parsen** (Kunde, Positionen, Beträge, Zahlungsziel)
3. **Pflichtfeld-Check starten**
4. **Rückfragen in Reihenfolge** (nur fehlende Felder):
   - Kundenname (vollständig)
   - Kundenadresse
   - Datum
   - Positionen / Positionsdetails
5. **Positionsvalidierung**: Beschreibung, Menge > 0, Preis > 0
6. **Preflight ausgeben**: `Alles vollständig` + Kurz-Zusammenfassung
7. **Steuermodus bestätigen**
8. **Belegnummer vergeben**
9. **PDF rendern**

Regel: Der Flow endet erst, wenn `missing_fields()` leer ist.
