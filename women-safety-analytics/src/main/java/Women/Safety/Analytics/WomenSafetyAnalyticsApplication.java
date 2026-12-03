
package Women.Safety.Analytics;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

import org.springframework.boot.persistence.autoconfigure.EntityScan;
import org.springframework.data.jpa.repository.config.EnableJpaRepositories;

@SpringBootApplication(scanBasePackages = {
		"Women.Safety.Analytics",
		"HerAnalytics"
})
@EntityScan(basePackages = "HerAnalytics.entity")
@EnableJpaRepositories(basePackages = "HerAnalytics.repository")
public class WomenSafetyAnalyticsApplication {

	public static void main(String[] args) {
		SpringApplication.run(WomenSafetyAnalyticsApplication.class, args);
	}
}
