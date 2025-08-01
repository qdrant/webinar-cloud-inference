#!/bin/bash

# Run the image built in build.sh
docker run -p 7860:7860 --env-file .env webinar-app
