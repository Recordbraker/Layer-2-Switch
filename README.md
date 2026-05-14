1 2

## Ex1
### Explicatie imagine
Pentru prima cerinta, in imagine se poate observa ca pachetul este trimis de pe host-ul 0 catre host-ul 2. Pachetul ajunge la switch-ul 0 de unde pleaca cu extensia .1Q catre switch-ul 1. Dupa ce a ajuns pachetul in switch-ul 1 se va scoate extensia .1Q si se va trimite catre host-ul 2.

## Ex2
### Explicatie imagine
Se trimite pachet de la host5 la host3, apoi la host2. Se poate observa ca ambele pachete ajung in switch-ul 2 unde li se schimba header-ul, de unde ajung in switch-ul 0 apoi in 1. De la switch-ul 1 pachetul catre host3 ajunge cu success la destinatie (este in acelasi vlan si au sumele nibble-urilor egale), pe cand pachetul catre host2 nu ajunge.

### Explicatie cod
Pentrut fiecare switch am citit din fisierul de config corespunzator si am pus intr-o tabela de dispersie informatiile respective astfel: cheia este numele interfetei, iar valoarea este vlan-ul corespunzator si am si o multime de legaturi trunk in care am memorat doar numele. Pachetele de broadcast se trimit la fel ca la ex1, iar pentru celelalte se tine cont de vlan-uri.
Aici avem 4 cazuri:
- Access - Access -  verific doar vlan id si suma
- Access - Trunk - pun tag si verirific
- Trunk - Access - iau tagul si verific
- Trunk - Trunk - las pachetul asa si trimit mai departe

## Dificultati intampinate
Nu reuseam sa pun datele bine in pachet si erau citite prost fapt care mi a facut degub foarte greu
Nu mi am dat seama ca trebuie sa tai legaturi si imi floda calculatorul
Atentie am hardcodat taierea legaturii dintre sw1 si sw2 astfel incat sa nu mai fie ciclu si sa se opreasca pachetele

## Auto-evaluare
Consider ca este o implementare care rezolva corect tema propusa si merita notare maxima pentru cerintele abordate.