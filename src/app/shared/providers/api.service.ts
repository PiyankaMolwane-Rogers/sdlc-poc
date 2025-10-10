import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { environment } from 'src/environments/environment';
import { catchError, Observable, of, throwError } from 'rxjs';
import { ConfigService } from '../../config.service';

interface HttpOptions {
  body?: any;
  headers?: any;
  reportProgress?: boolean;
  params?:
    | HttpParams
    | {
        [param: string]: string | string[];
      };
  responseType?: 'json';
  withCredentials?: boolean;
}

@Injectable({
  providedIn: 'root',
})
export class APIService {
  private readonly baseURL: any;


  constructor(private http: HttpClient, private configService: ConfigService) {
    // Use dynamic config if available, fallback to environment
    try {
      const config = this.configService.getConfig();
      this.baseURL = config.NODE_API_PATH;
      console.log('API SERVICE: Using dynamic config from .env');
      console.log('API SERVICE: baseURL set to', this.baseURL);
    } catch {
      this.baseURL = environment.apiURL;

      console.log('API SERVICE: Using environment fallback');
    }
    
    console.log('API SERVICE CONSTRUCTOR');
    console.log('UI-NODE CONNECTION: baseURL set to', this.baseURL);
  }

  parseParams(endPoint: string, pathParams?: string[]) {
    if (pathParams && pathParams.length > 0) {
      pathParams.forEach(param => {
        endPoint = endPoint + '/' + param;
      });
    }
    return endPoint;
  }

  get<T>(apiEndPoint: any, options?: HttpOptions, pathParams?: string[], operation?: string, fallbackResult?: any) {
    let endPoint = this.baseURL + this.parseParams(apiEndPoint, pathParams);
    console.log('UI-NODE CONNECTION: GET request to', endPoint);
    console.log('UI-NODE CONNECTION: Using baseURL', this.baseURL);
    return this.http.get<T>(endPoint, options).pipe(catchError(this.handleError<T>(operation, fallbackResult)));
  }

  post<T>(
    apiEndPoint: any,
    payload: any,
    options?: HttpOptions,
    pathParams?: string[],
    operation?: string,
    result?: any
  ) {
    let endPoint = this.baseURL + this.parseParams(apiEndPoint, pathParams);
    console.log('UI-NODE CONNECTION: POST request to', endPoint);
    console.log('UI-NODE CONNECTION: Using baseURL', this.baseURL);
    return this.http.post<T>(endPoint, payload, options).pipe(catchError(this.handleError<T>(operation, result)));
  }

  postML<T>(
    apiEndPoint: any,
    payload: any,
    options?: HttpOptions,
    pathParams?: string[],
    operation?: string,
    result?: any
  ) {
    let mlEndpoint;
    try {
      const config = this.configService.getConfig();
      mlEndpoint = config.ML_API_URL;
    } catch {
      mlEndpoint = environment.mlApiURL || environment.apiURL;
    }
    let endPoint = mlEndpoint + this.parseParams(apiEndPoint, pathParams);
    console.log('UI-NODE CONNECTION: ML POST request to', endPoint);
    return this.http.post<T>(endPoint, payload, options).pipe(catchError(this.handleError<T>(operation, result)));
  }


  put(apiEndPoint: any, payload: any, options?: HttpOptions, pathParams?: string[], operation?: string) {
    let endPoint = this.baseURL + this.parseParams(apiEndPoint, pathParams);
    return this.http.put(endPoint, payload, options).pipe(catchError(this.handleError(operation)));
  }

  delete(apiEndPoint: any, options?: HttpOptions, pathParams?: string[], operation?: string) {
    let endPoint = this.baseURL + this.parseParams(apiEndPoint, pathParams);
    return this.http.request('delete', endPoint, options).pipe(catchError(this.handleError(operation)));
  }

  getFromLocal<T>(
    apiEndPoint: any,
    options?: HttpOptions,
    pathParams?: string[],
    operation?: string,
    fallbackResult?: any
  ) {
    let endPoint = this.parseParams(apiEndPoint, pathParams);
    return this.http.get<T>(endPoint, options).pipe(catchError(this.handleError<T>(operation, fallbackResult)));
  }

  // patch(
  //   apiEndPoint: any,
  //   payload: any,
  //   options?: HttpOptions,
  //   pathParams?: string[]
  // ) {
  //   let endPoint =
  //     this.baseURL +
  //     this.getServiceURL(apiEndPoint.service) +
  //     this.parseParams(apiEndPoint.endPoint, pathParams);

  //   if (apiEndPoint.noAuthorizationHeader) {
  //     endPoint += '#noauthorization';
  //   }

  //   return this.http.patch(endPoint, payload, options);
  // }

  private handleError<T>(operation = 'operation', result?: T) {
    return (error: any): Observable<T> => {
      let errorMessage = '';
      // if (error.error instanceof ErrorEvent)
      //   errorMessage = error?.error?.message;
      // else errorMessage = error.message;
      errorMessage = error?.error?.message;
      console.log(`${operation} failed with Error: ${errorMessage}`);
      // this.notificationService.notify('error', errorMessage, {});
      return result ? of(result as T) : throwError(() => error);
    };
  }
}
