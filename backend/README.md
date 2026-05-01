# Incident Management System (IMS)

## Overview

This project simulates a real-world SRE incident management system.

## Features

* Signal ingestion API
* Redis queue
* Worker processing
* Debouncing logic
* MongoDB storage
* Incident lifecycle (OPEN → CLOSED)
* RCA support

## Architecture

Client → FastAPI → Redis → Worker → MongoDB

## Setup

1. Start MongoDB
2. Start Redis
3. Run backend
4. Run worker

## Endpoints

* POST /signals
* POST /incident/close
* GET /health
