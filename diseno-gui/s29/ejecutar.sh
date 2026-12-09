#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out
javac -encoding UTF-8 -d out $(find src/main/java src/test/java -name '*.java' | sort)
java -cp out edu.unas.fiis.mesati.App
java -cp out edu.unas.fiis.mesati.PruebasS29
