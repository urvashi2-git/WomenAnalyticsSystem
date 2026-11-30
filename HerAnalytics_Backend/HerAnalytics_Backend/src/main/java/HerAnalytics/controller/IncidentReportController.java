
package HerAnalytics.controller;

import java.util.List;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import HerAnalytics.entity.IncidentReport;
import HerAnalytics.sevice.IncidentReportService;

@RestController
@RequestMapping("/api/reports")
@CrossOrigin(origins = "*")
public class IncidentReportController {

    private final IncidentReportService service;

    public IncidentReportController(IncidentReportService service) {
        this.service = service;
    }

    // Get all reports
    @GetMapping
    public List<IncidentReport> getAllReports() {
        return service.getAllReports();
    }

    // Get report by ID
    @GetMapping("/{id}")
    public ResponseEntity<?> getReportById(@PathVariable Long id) {
        return service.getReportById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    // Submit new report
    @PostMapping
    public ResponseEntity<IncidentReport> submitReport(
            @RequestBody IncidentReport report) {
        IncidentReport savedReport = service.saveReport(report);
        return ResponseEntity.ok(savedReport);
    }

    // Update report
    @PutMapping("/{id}")
    public ResponseEntity<?> updateReport(
            @PathVariable Long id,
            @RequestBody IncidentReport report) {
        try {
            return ResponseEntity.ok(service.updateReport(id, report));
        } catch (RuntimeException exception) {
            return ResponseEntity.notFound().build();
        }
    }

    // Delete report
    @DeleteMapping("/{id}")
    public ResponseEntity<?> deleteReport(@PathVariable Long id) {
        if (service.getReportById(id).isEmpty()) {
            return ResponseEntity.notFound().build();
        }

        service.deleteReport(id);
        return ResponseEntity.ok("Report deleted successfully");
    }
}
