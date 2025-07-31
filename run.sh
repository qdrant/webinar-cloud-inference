#!/bin/bash

# Run the image built in build.sh
docker run -p 8000:8000 --env-file .env webinar-app
