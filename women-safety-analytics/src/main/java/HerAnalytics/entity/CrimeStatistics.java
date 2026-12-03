
package HerAnalytics.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "crime_statistics")
public class CrimeStatistics {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "stat_id")
    private Long statId;

    @Column(name = "state_id")
    private Integer stateId;

    @Column(name = "category_id")
    private Integer categoryId;

    @Column(name = "crime_year")
    private Integer crimeYear;

    @Column(name = "cases_reported")
    private Integer casesReported;

    @Column(name = "data_source")
    private String dataSource;

    @Column(name = "remarks")
    private String remarks;

    public CrimeStatistics() {
    }

    public Long getStatId() {
        return statId;
    }

    public void setStatId(Long statId) {
        this.statId = statId;
    }

    public Integer getStateId() {
        return stateId;
    }

    public void setStateId(Integer stateId) {
        this.stateId = stateId;
    }

    public Integer getCategoryId() {
        return categoryId;
    }

    public void setCategoryId(Integer categoryId) {
        this.categoryId = categoryId;
    }

    public Integer getCrimeYear() {
        return crimeYear;
    }

    public void setCrimeYear(Integer crimeYear) {
        this.crimeYear = crimeYear;
    }

    public Integer getCasesReported() {
        return casesReported;
    }

    public void setCasesReported(Integer casesReported) {
        this.casesReported = casesReported;
    }

    public String getDataSource() {
        return dataSource;
    }

    public void setDataSource(String dataSource) {
        this.dataSource = dataSource;
    }

    public String getRemarks() {
        return remarks;
    }

    public void setRemarks(String remarks) {
        this.remarks = remarks;
    }
}
