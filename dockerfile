FROM rocker/r-ver:4.3.0

COPY dashboard.R /app/
COPY data/runData.db /app/

RUN R -e "install.packages('shiny', dependencies=TRUE, repos='http://cran.rstudio.com')"
RUN R -e "install.packages('shinythemes', dependencies=TRUE, repos='http://cran.rstudio.com')"
RUN R -e "install.packages('highcharter', dependencies=TRUE, repos='http://cran.rstudio.com')"
RUN R -e "install.packages('ggplot', dependencies=TRUE, repos='http://cran.rstudio.com')"
RUN R -e "install.packages('RSQlite', dependencies=TRUE, repos='http://cran.rstudio.com')"
RUN R -e "install.packages('dplyr', dependencies=TRUE, repos='http://cran.rstudio.com')"
RUN R -e "install.packages('DT', dependencies=TRUE, repos='http://cran.rstudio.com')"

CMD R -e "source('/app/dashboard.R')"