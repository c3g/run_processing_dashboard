FROM rocker/r-ver:4.3.1

LABEL maintainer="USER huang.jie_ying@computationalgenomics.ca"

RUN apt-get update && apt-get install -y --no-install-recommends \
    sudo \
    libcurl4-gnutls-dev \
    libcairo2-dev \
    libxt-dev \
    libssl-dev \
    libssh2-1-dev \
    && rm -rf /var/lib/apt/lists/*

RUN R -e "install.packages(c('shiny','shinythemes','ggplot','RSQLite','dplyr','DT'))"
RUN R -e "install.packages('highcharter', dependencies=TRUE)"

# adds user 
RUN addgroup --system app \
    && adduser --system --ingroup app app
# changes workdir to home folder of app user
WORKDIR /home/app

COPY RunDashboard/data/runData.db /home/app
COPY RunDashboard/app.R /home/app

#changes user
USER app

CMD ["R", "-e", "shiny::runApp('/home/app', host='0.0.0.0', port=3838)"]
EXPOSE 3838
