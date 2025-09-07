# <Module Name>

[![Build Status](https://img.shields.io/travis/<your-repo>/<module>.svg)](https://travis-ci.org/<your-repo>/<module>)
[![License](https://img.shields.io/badge/license-BSD%203--Clause-blue.svg)](LICENSE)

## Overview

`GR-MOKU` is a GNU Radio Out-Of-Tree (OOT) module that provides a **blocks created to control and retrieve data from Liquid Instruments Moku devices**.

This module includes:
- `Moku Controller` — This block controls a Moku device to generate a tone at a specified frequency and bandwidth.
- ...

## Author

**Upul Bulathsinhala** — *Senior Software Engineer*
- GitHub: [upul-li](https://github.com/<github_username>)
- Email: <upul@liquidinstruments.com>


## Requirements

- GNU Radio version: `>= 3.11`
- C++ compiler (e.g., GCC)
- Dependencies:
  - `Python 3 and python3-dev`
  - `Liquid Instruments Moku API client`

## Installation

### From Source

```bash
git clone https://github.com/<your-username>/<module>.git
cd <module>
mkdir build
cd build
cmake ..
make
sudo make install
sudo ldconfig
