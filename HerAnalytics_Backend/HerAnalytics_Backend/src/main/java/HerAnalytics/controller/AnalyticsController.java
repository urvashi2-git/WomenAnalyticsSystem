
package HerAnalytics.controller;

import java.util.HashMap;
import java.util.Map;

import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import HerAnalytics.repository.CrimeStatisticsRepository;
import HerAnalytics.repository.IncidentReportRepository;

@RestController
@RequestMapping("/api/analytics")
@CrossOrigin(origins = "*")
public class AnalyticsController {

    private final CrimeStatisticsRepository crimeRepository;
    private final IncidentReportRepository reportRepository;

    public AnalyticsController(
            CrimeStatisticsRepository crimeRepository,
            IncidentReportRepository reportRepository) {
        this.crimeRepository = crimeRepository;
        this.reportRepository = reportRepository;
    }

    @GetMapping("/summary")
    public Map<String, Object> getSummary() {

        Map<String, Object> summary = new HashMap<>();

        summary.put("totalCrimeRecords", crimeRepository.count());
        summary.put("totalIncidentReports", reportRepository.count());

        return summary;
    }
}
