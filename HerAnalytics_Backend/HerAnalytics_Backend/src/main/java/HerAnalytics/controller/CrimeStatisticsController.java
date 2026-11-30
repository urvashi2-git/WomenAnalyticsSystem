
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

import HerAnalytics.entity.CrimeStatistics;
import HerAnalytics.sevice.CrimeStatisticsService;

@RestController
@RequestMapping("/api/crime-statistics")
@CrossOrigin(origins = "*")
public class CrimeStatisticsController {

    private final CrimeStatisticsService service;

    public CrimeStatisticsController(CrimeStatisticsService service) {
        this.service = service;
    }

    // Get all crime statistics
    @GetMapping
    public List<CrimeStatistics> getAllStatistics() {
        return service.getAllStatistics();
    }

    // Get statistics by ID
    @GetMapping("/{id}")
    public ResponseEntity<CrimeStatistics> getStatisticsById(
            @PathVariable Long id) {

        return service.getStatisticsById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    // Add new crime statistics
    @PostMapping
    public CrimeStatistics addStatistics(
            @RequestBody CrimeStatistics statistics) {

        return service.saveStatistics(statistics);
    }

    // Update crime statistics
    @PutMapping("/{id}")
    public ResponseEntity<CrimeStatistics> updateStatistics(
            @PathVariable Long id,
            @RequestBody CrimeStatistics statistics) {

        return service.getStatisticsById(id)
                .map(existing -> {
                    existing.setCrimeCategory(statistics.getCrimeCategory());
                    existing.setState(statistics.getState());
                    existing.setTotalCases(statistics.getTotalCases());
                    existing.setYear(statistics.getYear());

                    return ResponseEntity.ok(
                            service.saveStatistics(existing));
                })
                .orElse(ResponseEntity.notFound().build());
    }

    // Delete crime statistics
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteStatistics(@PathVariable Long id) {

        if (service.getStatisticsById(id).isEmpty()) {
            return ResponseEntity.notFound().build();
        }

        service.deleteStatistics(id);
        return ResponseEntity.noContent().build();
    }
}
