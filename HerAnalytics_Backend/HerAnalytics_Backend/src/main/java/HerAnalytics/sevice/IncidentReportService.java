
package HerAnalytics.sevice;

import java.util.List;
import java.util.Optional;

import org.springframework.stereotype.Service;

import HerAnalytics.entity.IncidentReport;
import HerAnalytics.repository.IncidentReportRepository;

@Service
public class IncidentReportService {

    private final IncidentReportRepository repository;

    public IncidentReportService(IncidentReportRepository repository) {
        this.repository = repository;
    }

    // Get all incident reports
    public List<IncidentReport> getAllReports() {
        return repository.findAll();
    }

    // Get report by ID
    public Optional<IncidentReport> getReportById(Long id) {
        return repository.findById(id);
    }

    // Submit new report
    public IncidentReport saveReport(IncidentReport report) {
        report.setStatus("PENDING");
        return repository.save(report);
    }

    // Update report
    public IncidentReport updateReport(Long id, IncidentReport report) {
        IncidentReport existing = repository.findById(id)
                .orElseThrow(() -> new RuntimeException("Report not found"));

        existing.setReporterName(report.getReporterName());
        existing.setReporterContact(report.getReporterContact());
        existing.setCategory(report.getCategory());
        existing.setState(report.getState());
        existing.setCity(report.getCity());
        existing.setDescription(report.getDescription());
        existing.setIncidentDate(report.getIncidentDate());
        existing.setAnonymous(report.isAnonymous());
        existing.setStatus(report.getStatus());

        return repository.save(existing);
    }

    // Delete report
    public void deleteReport(Long id) {
        repository.deleteById(id);
    }
}
