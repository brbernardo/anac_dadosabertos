# ANAC Open Data

This repository contains open datasets provided by the **Brazilian National Civil Aviation Agency (ANAC)**. The datasets cover key aspects of civil aviation in Brazil, including airports, aerodromes, airlines, and operational statistics.

## Dataset Overview

The datasets include information such as:

* **Aerodromes and Airports**: Public and private aerodromes, including location and infrastructure details.
* **Airlines and Operators**: Licensed operators and their operational information.
* **Flight Statistics**: Passenger traffic, cargo, and flight movements.
* **Regulatory Information**: Certifications, authorizations, and other aviation-related public records.

All datasets are organized with **normalized filenames and folder names**, ensuring compatibility and consistency for analysis.

## Dataset Structure

```
dados_abertos_anac/
├─ Aerodromos_Publicos/
│  └─ *.csv
├─ Companhias_Aereas/
│  └─ *.csv
├─ Movimentos_de_Voo/
│  └─ *.csv
├─ Outros/
│  └─ *.csv
```

* Each folder represents a category of data.
* Files inside the folders correspond to individual datasets provided by ANAC.
* Filenames are normalized: spaces replaced with underscores, accents removed.

## Usage

These datasets can be used for:

* Data analysis and visualization.
* Research in aviation, logistics, and transportation.
* Integration into data pipelines and applications.

### Accessing the Data

All datasets are available as CSV files in their respective folders. Filenames are formatted for **easy access in scripts and programs**.

## License

This dataset is provided under the **MIT License**.

---
