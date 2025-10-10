import { Component } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';
import { ThemeService } from './shared/providers/theme.service';
import { LocationStrategy } from '@angular/common';
import { PathPreserveQueryLocationStrategy } from '../preserve-queryParam';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.scss'],
  providers: [{ provide: LocationStrategy, useClass: PathPreserveQueryLocationStrategy }],
  standalone: false,
})
export class AppComponent {
  title = 'Generative AI Model Studio';
  public markdown = `# Business Requirements Document\n\n## Introduction\n\nThis document outlines the business requirements for a web-based plan recommendation tool for a leading Telecom company. The tool is intended to help customers identify the most suitable plan based on their specific needs. The recommendation tool will be an integral part of the main website, available 24x7, and accessible through two modes: directly as a standalone service on the website and within the chatbot on the main website.\n\n## Requirements\n\n1. **Web-Based Recommendation Tool:** The system should be developed as a web-based tool, allowing users to access it anytime, anywhere.\n\n2. **Integration with Main Website:** The tool should be integrated into the main website of the telecom company, ensuring seamless navigation for the users.\n\n3. **Questionnaire-Based Recommendation:** The tool should include a set of questions to understand the user's needs and preferences. Based on the responses, the tool should provide suitable plan recommendations.\n\n4. **24x7 Availability:** The tool should be available 24x7, providing uninterrupted service to the customers.\n\n5. **Two Modes of Exposure:** The tool should be accessible directly from the website and also within the chatbot on the main website.\n\n6. **User-Friendly Interface:** The tool should have an intuitive and easy-to-navigate interface that caters to all types of users.\n\n7. **Data Security and Privacy:** The tool must ensure the privacy and security of the user's data.\n\n## Assumptions and Dependencies\n\n- It is assumed that the company's current web infrastructure can support the integration of the new recommendation tool.\n- The project depends on the availability and reliability of the company's data on the various plans and their features.\n\n## Success Metrics and KPIs\n\n- **User Engagement:** Increase in the 
number of users interacting with the recommendation tool.\n- **Conversion Rate:** Increase in the number of users who 
choose a plan based on the tool's recommendation.\n- **Customer Satisfaction:** Improvement in customer satisfaction scores due to the ease of finding suitable placores due to the ease of finding suitable plans.\n\n## Risks and Mitigation Strategies\n\n**Risk:** Inadequate understan recommendations.\n\n**Mitigation Strategy:anding of user needs leading to unsuitable plan recommendations.\n\n**Mitigation Strategy:** Regularly update the set r needs accurately.\n\n**Risk:** Data securit
of questions based on user feedback and market research to ensure the tool understands user needs accurately.\n\n**Ris measures and make the data privacy policies k:** Data security and privacy concerns may deter users from using the tool.\n\n**Mitigation Strategy:** Implement robation Strategy:** Regular maintenance and monust data security measures and make the data privacy policies transparent to the users.\n\n**Risk:** Technical issues 
leading to downtime and unavailability of the tool.\n\n**Mitigation Strategy:** Regular maintenance and monitoring of 
the system, along with prompt technical support to ensure 24x7 availability. `;
  constructor(private translate: TranslateService) {
    // this language will be used as a fallback when a translation isn't found in the current language
    translate.setDefaultLang('en');

    // the lang to use, if the lang isn't available, it will use the current loader to get them
    translate.use('en');
  }
}
