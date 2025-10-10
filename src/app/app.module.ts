import { APP_INITIALIZER, NgModule } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { BrowserAnimationsModule } from '@angular/platform-browser/animations';
import { HttpClient, HTTP_INTERCEPTORS, provideHttpClient, withInterceptorsFromDi } from '@angular/common/http';

import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';
import { TranslateModule, TranslateLoader } from '@ngx-translate/core';
import { TranslateHttpLoader } from '@ngx-translate/http-loader';
import { NgxSpinnerModule } from 'ngx-spinner';
import { SharedModule } from './shared/shared.module';
import { PagesComponent } from './pages/pages.component';
import { AppConfigService } from './app-config.service';

import { AppInterceptor } from './app-interceptor';
import { CustomTranslationService } from './custom-translation.service';
import { APIService } from './shared/providers/api.service';
import { LocationStrategy } from '@angular/common';
import { PathPreserveQueryLocationStrategy } from '../preserve-queryParam';

import { environment } from 'src/environments/environment';
import { ConfigService } from './config.service';

console.log('APP MODULE: Environment loaded');
console.log('UI-NODE CONNECTION: Environment apiURL is', environment.apiURL);
console.log('UI-NODE CONNECTION: Environment assetURL is', environment.assetURL);

const appInitializerFn = (appConfig: AppConfigService, configService: ConfigService) => {
  return async () => {
    console.log('APP INITIALIZER: Starting app initialization');
    console.log('UI-NODE CONNECTION: Loading runtime configuration from .env');
    await configService.loadConfig();
    console.log('UI-NODE CONNECTION: About to load app config from Node');
    return appConfig.loadAppConfig();
  };
};



export function HttpLoaderFactory(http: HttpClient) {
  return new TranslateHttpLoader(http, './assets/i18n/', '.json');
}
@NgModule({
  declarations: [AppComponent, PagesComponent],
  bootstrap: [AppComponent],
  imports: [
    BrowserModule,
    BrowserAnimationsModule,
    AppRoutingModule,
    NgxSpinnerModule,
    SharedModule,
    TranslateModule.forRoot({
      loader: {
        provide: TranslateLoader,
        // useFactory: HttpLoaderFactory,
        useClass: CustomTranslationService,
        deps: [APIService],
      },
    }),
    BrowserAnimationsModule,

  ],
  providers: [
    { provide: LocationStrategy, useClass: PathPreserveQueryLocationStrategy },

    AppConfigService,
    {
      provide: APP_INITIALIZER,
      useFactory: appInitializerFn, // Always use app initializer, Keycloak disable/enable handled in config
      multi: true,
      deps: [AppConfigService, ConfigService],
    },
    { provide: HTTP_INTERCEPTORS, useClass: AppInterceptor, multi: true },
    provideHttpClient(withInterceptorsFromDi()),
  ],
})
export class AppModule {}
