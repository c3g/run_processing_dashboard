# Load packages ----------------------------------------------------------------

library(shiny)
library(dplyr)
library(highcharter)
library(shinythemes)
library(DT)
library(DBI)
library(RPostgres)
library(ini)

(.packages())

# UI ---------------------------------------------------------------------------

ui <- fluidPage(
  theme = shinytheme("cerulean"),
  title = "DashRun'R",
  #css elements for navigation bar
  tags$style(HTML("
      #navbar {
          padding: 50px;
          height: 100%;
          position: fixed;
          right: 0;
          background-color: #FBF8EF;
          border-radius: 10px;
      }
    ")),
  fluidRow(
    # Outputs ------------------------------------------------------------------
    column(9,
      # loads image before
      conditionalPanel(
        condition = "input.submit == false",
        br(), br(),
        HTML('<center><img src="logo.png", height = 400></center>'),
        HTML('<center><h2>To get started, select dates then click 
              "Submit dates"</h2></center>')
      ),
      conditionalPanel(
        condition = "input.submit",
        HTML('<img src="footer.png", height = 200>'),
        highchartOutput("mainPlot"),
        # Manages tabs
        tabsetPanel(id = "tabs", type = "tabs",
                    tabPanel("Summary",
                             helpText("Summary of all data points within 
                                      selected date range."),
                             tableOutput("summary")),
                    
                    tabPanel("Per project ID",
                             helpText("Summary grouped by project ID."),
                             tableOutput("project")),
                    
                    tabPanel("Per instrument", 
                             helpText("Summary grouped by instrument."),
                             tableOutput("instrument")),
                    
                    tabPanel("Per sequencing type",
                             helpText("Summary grouped by sequencing type."),
                             tableOutput("assay"))),
      ),
      
      DT::dataTableOutput("data")
    ), #column
    
    # Inputs -------------------------------------------------------------------
    column(3,
           id = "navbar",
      
      h4("Load dataset"),
      
      helpText("Submit dates to view report for selected time period."),
      
      dateRangeInput(inputId = "dates",
                     start = Sys.Date()-100,
                     label = "Choose a time frame to view"),
      
      actionButton(inputId = "submit",
                   label = "Submit dates"),
     
       #displays after dates are submitted
      conditionalPanel(
        condition = "input.submit",
        checkboxInput(
          inputId = "table",
          label = "Show data table of dates selected",
          value = FALSE),
        
        br(),
        
        h4("Graph options"),
        
        helpText("Changes metric used to plot line graph"),
        
        selectInput(
          inputId = "y",
          label = "Choose metric",
          choices = c("Number of samples" = "numsamples", 
                      "Number of bases" = "sumbases", 
                      "Average depth" = "avgdepth", 
                      "Average yield" = "avgyield", 
                      "Average duplication rate" = "avgdup", 
                      "Average Q30" = "avgq30",
                      "Average VCF Depth" = "avgvcfdepth")),
        
        checkboxInput(
          inputId = "zero",
          label = "Set y-axis to start at 0",
          value = FALSE),
              
        br(),
        
        h4("Download tables"),
        helpText("Download datasets generated in .csv format"),
        
        selectInput(
          inputId = "dldata",
          label = "Choose which dataset to download",
          choices = c("Summary table" = "summary", 
                      "Per project ID" = "projectId", 
                      "Per instrument" = "instrument", 
                      "Per sequencing type" = "seqtype",
                      "Full data table of dates selected" = "fulldata")),
        
        downloadButton("downloadData", "Download")
      ),
    )
  ) #fluidrow
  ) #fluidpage

# SERVER -----------------------------------------------------------------------

server <- function(input, output) {
  
  # Getting db config file from environment variable
  
  # Parsing config file
  dbconfig <- read.ini(Sys.getenv("RP_DASHBOARD_INI"))
  dbconfig <- dbconfig$postgresql
  
  # Database connect -----
  con <- DBI::dbConnect(RPostgres::Postgres(),
                        host = dbconfig$host,
                        dbname = dbconfig$database,
                        user = dbconfig$user,
                        password = dbconfig$password,
                        port = dbconfig$port)
  
  # Create tables if not there
  DBI::dbGetQuery(con, "CREATE TABLE IF NOT EXISTS runs (
                              run_id varchar(20),
                              instrument varchar(20),
                              flowcell varchar(20),
                              seqtype varchar(20),
                              seqdate date,
                              PRIMARY KEY (run_id)
                              );")
  DBI::dbGetQuery(con, "CREATE TABLE IF NOT EXISTS project_entry (
                              entry_id varchar(20),
                              project_id varchar(20),
                              run_id varchar(20),
                              avgDepth numeric,
                              avgDup numeric,
                              avgQ30 numeric,
                              avgYield numeric,
                              numSamples integer,
                              sumBases bigint,
                              avgVCFDepth numeric,
                              PRIMARY KEY (entry_id),
                              FOREIGN KEY (run_id) REFERENCES runs(run_id)
                              );")
  alldf <- DBI::dbGetQuery(con, "SELECT * FROM runs NATURAL JOIN project_entry")
  alldf$seqdate <- as.Date(alldf$seqdate)
  dbDisconnect(con)
  
  #---- date selection
  runsdf <- eventReactive(input$submit, {
    alldf %>% filter(between(seqdate, input$dates[1], input$dates[2]))
  })
  
  # Plot -----------------------------------------------------------------------
  #---- df with only metrics selected
  plot_df <- reactive({
    validate(
      need(nrow(runsdf()) > 0 , "No data for period selected. Please select another date range then click 'Submit dates'")
    )
    
    grouping_column <- switch (input$tabs,
                               "Per project ID" = "project_id",
                               "Per instrument" = "instrument",
                               "Per sequencing type" = "seqtype",
                               NULL)
    
    if (input$tabs == "Summary") {
      df <- runsdf() %>%
        select(seqdate, input$y) %>%
        rename(x_date = seqdate, y_metric = input$y)
    } else{
    df <- runsdf() %>%
      select(seqdate, input$y, all_of(grouping_column)) %>%
      rename(x_date = seqdate,
             y_metric = input$y,
             group = !!sym(grouping_column)) %>%
      mutate(group = as.factor(group))
    }
    df
  })  
  
  #---- plot subtitle
  selected_dates <- reactive({
    paste(input$dates[1], "to", input$dates[2])
  })
  
  #---- main graph
  output$mainPlot <- renderHighchart({
    if (input$tabs == "Summary") {
      hc <- highchart() %>%
        hc_add_series(data = plot_df(), 
                      type = "scatter",
                      hcaes(x = x_date, y = y_metric))
    } else{
      hc <- highchart() %>%
        hc_add_series(data = plot_df(), 
                      type = "scatter",
                      hcaes(x = x_date, y = y_metric, group = group))
    }

    
    hc <- hc %>%
      hc_xAxis(type = "datetime", 
               dateTimeLabelFormats = list(day = '%y-%m-%d'), 
               title = list(text = "Date"))
    
    # switches the y label depending on metric selected
    y_label <- switch (input$y,
                       numsamples = "Number of samples sequenced",
                       sumbases = "Number of bases sequenced in millions of bases",
                       avgdepth = "Average sequencing depth", 
                       avgyield = "Average yield",
                       avgdup = "Average duplication rate",
                       avgq30 = "Average q30 score",
                       avgvcfdepth = "Average depth at sites in VCF file"
    )
    
    #shows data when hovered
    tooltip <- paste("Date: {point.x:%y-%m-%d} <br>",
                     y_label,
                     ": {point.y}")
    
    # Sets y-axis to 0 if option selected
    if (input$zero){
      hc <- hc %>%
        hc_yAxis(title = list(text = y_label), min = 0)
    } else {
      hc <- hc %>%
        hc_yAxis(title = list(text = y_label))
    }
    
    # formats labels and subtitle
    hc <- hc %>%
      hc_subtitle(text = paste(y_label, "over time from", 
                               selected_dates())) %>%
      hc_title(text = y_label) %>%
      hc_tooltip(pointFormat = tooltip)
    hc
  })
  
  
  # Tables ---------------------------------------------------------------------
  #---- summary tab
  summaryTable <- reactive({
    projects <- n_distinct(runsdf()$project_id)
    runs <- n_distinct(runsdf()$run_id)
    samples <- sum(runsdf()$numsamples, na.rm = T)
    depth <- mean(runsdf()$avgdepth, na.rm = T)
    yield <- mean(runsdf()$avgyield, na.rm = T)
    q30 <- mean(runsdf()$avgq30, na.rm = T)
    bases <- format(sum(runsdf()$sumbases, na.rm = T)/1000000, 2)
    dupRate <- mean(runsdf()$avgdup, na.rm = T)
    VCFDepth <- mean(runsdf()$avgvcfdepth, na.rm = T)
    
    summaryTable <- data.frame(projects, runs, samples, bases, depth, yield, q30, dupRate, VCFDepth) 
    newCols <- c("Number of projects", "Number of runs", "Total samples",
                      "Bases sequenced in millions of bases", "Average depth",
                      "Average yield", "Average q30", "Average duplication rate",
                      "Average depth at sites in VCF file")
    summaryTable <- summaryTable %>% rename(!!!setNames(names(summaryTable), newCols))
  })
  
  output$summary <- renderTable({
    summaryTable()
  })
  
  #---- per project id tab
  projectTable <- reactive({
    projectTable <- runsdf() %>% group_by(project_id) %>% 
      summarise(
        runs = n_distinct(run_id),
        samples = sum(numsamples, na.rm = T),
        bases = format(sum(sumbases, na.rm = T)/1000000, 2),
        depth = mean(avgdepth, na.rm = T),
        yield = mean(avgyield, na.rm = T),
        q30 = mean(avgq30, na.rm = T),
        dupRate = mean(avgdup, na.rm = T),
        VCFDepth = mean(avgvcfdepth, na.rm = T)
      )
    
    newCols <- c("Project ID", "Number of runs", "Total samples",
                 "Bases sequenced in millions of bases", "Average depth",
                 "Average yield", "Average q30", "Average duplication rate",
                 "Average depth at sites in VCF file")
    projectTable <- projectTable %>% rename(!!!setNames(names(projectTable), newCols))
  })
  
  output$project <- renderTable({
    projectTable()
  })
  
  
  #---- per instrument tab
  instrumentTable <- reactive({
    instrumentTable <- runsdf() %>% group_by(instrument) %>% 
      summarise(
        runs = n_distinct(run_id),
        samples = sum(numsamples, na.rm = T),
        bases = format(sum(sumbases, na.rm = T)/1000000, 2),
        depth = mean(avgdepth, na.rm = T),
        yield = mean(avgyield, na.rm = T),
        q30 = mean(avgq30, na.rm = T),
        dupRate = mean(avgdup, na.rm = T),
        VCFDepth = mean(avgvcfdepth, na.rm = T)
      )
    
    newCols <- c("Instrument ID", "Number of runs", "Total samples",
                 "Bases sequenced in millions of bases", "Average depth",
                 "Average yield", "Average q30", "Average duplication rate",
                 "Average depth at sites in VCF file")
    instrumentTable <- instrumentTable %>% rename(!!!setNames(names(instrumentTable), newCols))
  })
  
  output$instrument <- renderTable({
    instrumentTable()
  })
  
  
  #---- per seqtype tab
  assayTable <- reactive({
    assayTable <- runsdf() %>% group_by(seqtype) %>% 
      summarise(
        runs = n_distinct(run_id),
        samples = sum(numsamples, na.rm = T),
        bases = format(sum(sumbases, na.rm = T)/1000000, 2),
        depth = mean(avgdepth, na.rm = T),
        yield = mean(avgyield, na.rm = T),
        q30 = mean(avgq30, na.rm = T),
        dupRate = mean(avgdup, na.rm = T),
        VCFDepth = mean(avgvcfdepth, na.rm = T)
      )
    
    newCols <- c("Sequencing type", "Number of runs", "Total samples",
                 "Bases sequenced in millions of bases", "Average depth",
                 "Average yield", "Average q30", "Average duplication rate",
                 "Average depth at sites in VCF file")
    assayTable <- assayTable %>% rename(!!!setNames(names(assayTable), newCols))
  })
  
  output$assay <- renderTable({
    assayTable()
  })
  
  #---- shows datatable of what was selected
  output$data <- DT::renderDataTable({
    if (input$table){
      DT::datatable(
        runsdf(), escape = FALSE,
        caption = "If too large to be fully displayed, click anywhere inside
        table then use arrow keys for horizontal scrolling",
        options = list(
          scrollX = TRUE
        )
      )
       }
  })

  # Downloads ------------------------------------------------------------------
  downldata <- reactive({
    switch (input$dldata,
            summary = summaryTable(),
            projectId = projectTable(),
            instrument = instrumentTable(),
            seqtype = assayTable(),
            fulldata = runsdf())
  })
  
  #creates the download file name
  filename <- reactive({
    paste(input$dldata, input$dates[1], "_to_", input$dates[2], ".csv", sep = "")
  })
  
  #downloads the data
  output$downloadData <- downloadHandler(
    filename = function() {
      paste(filename())},
    content = function(file) {
      write.csv(downldata(), file)
    })
}

# Create a Shiny app object ----------------------------------------------------

shinyApp(ui = ui, server = server)
