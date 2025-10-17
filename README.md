<Titanic API - Docker>
A containerized REST API for Titanic dataset analysis. Built with Flask, pandas, and SQLite.

<Build and start the container>
docker-compose up --build

<API Endpoints>:
/                       GET     API info
/api/stats              GET     Overall statistics
/api/passengers         GET     List passengers
/api/passengers/<id>    GET     Get specific passenger
/api/survival-by-class  GET     Survival rates by class
/api/survival-by-gender GET     Survival rates by gender
/api/age-distribution   GET     Age distribution stats
/api/survival-detailed  GET     Detailed survival breakdown

<Docker Commands Cheat Sheet>
# build image with tag
docker build -t titanic-api .

# build without cache (fresh build)
docker build --no-chche -t ttanic-api

# view all images
docker images
