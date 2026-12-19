# ZAP Scanning Report

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 0 |
| Medium | 0 |
| Low | 0 |
| Informational | 3 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Low | Warning |  | ZAP warnings logged - see the zap.log file for details | 8    |
| Info | Informational |  | Percentage of network failures | 1 % |
| Info | Informational | http://127.0.0.1:8000 | Percentage of responses with status code 2xx | 9 % |
| Info | Informational | http://127.0.0.1:8000 | Percentage of responses with status code 4xx | 90 % |
| Info | Informational | http://127.0.0.1:8000 | Percentage of endpoints with content type application/json | 99 % |
| Info | Informational | http://127.0.0.1:8000 | Percentage of endpoints with content type text/plain | 2 % |
| Info | Informational | http://127.0.0.1:8000 | Percentage of endpoints with method GET | 72 % |
| Info | Informational | http://127.0.0.1:8000 | Percentage of endpoints with method POST | 27 % |
| Info | Informational | http://127.0.0.1:8000 | Count of total endpoints | 130    |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| A Client Error response code was returned by the server | Informational | 129 |
| Non-Storable Content | Informational | Systemic |
| User Agent Fuzzer | Informational | Systemic |




## Alert Detail



### [ A Client Error response code was returned by the server ](https://www.zaproxy.org/docs/alerts/100000/)



##### Informational (High)

### Description

A response code of 422 was returned by the server.
This may indicate that the application is failing to handle unexpected input correctly.
Raised by the 'Alert on HTTP Response Code Error' script

* URL: http://127.0.0.1:8000
  * Node Name: `http://127.0.0.1:8000`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `http://127.0.0.1:8000 (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/
  * Node Name: `http://127.0.0.1:8000/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/%3Fname=abc
  * Node Name: `http://127.0.0.1:8000/ (name)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.DS_Store
  * Node Name: `http://127.0.0.1:8000/.DS_Store`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/._darcs
  * Node Name: `http://127.0.0.1:8000/._darcs`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.bzr
  * Node Name: `http://127.0.0.1:8000/.bzr`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.env
  * Node Name: `http://127.0.0.1:8000/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.git/config
  * Node Name: `http://127.0.0.1:8000/.git/config`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.hg
  * Node Name: `http://127.0.0.1:8000/.hg`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.htaccess
  * Node Name: `http://127.0.0.1:8000/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.idea/WebServers.xml
  * Node Name: `http://127.0.0.1:8000/.idea/WebServers.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.php_cs.cache
  * Node Name: `http://127.0.0.1:8000/.php_cs.cache`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.ssh/id_dsa
  * Node Name: `http://127.0.0.1:8000/.ssh/id_dsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.ssh/id_rsa
  * Node Name: `http://127.0.0.1:8000/.ssh/id_rsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.svn/entries
  * Node Name: `http://127.0.0.1:8000/.svn/entries`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.svn/wc.db
  * Node Name: `http://127.0.0.1:8000/.svn/wc.db`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/.zap2539082792641569685
  * Node Name: `http://127.0.0.1:8000/.zap2539082792641569685`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/7709596866065441995
  * Node Name: `http://127.0.0.1:8000/7709596866065441995`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/BitKeeper
  * Node Name: `http://127.0.0.1:8000/BitKeeper`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/CHANGELOG.txt
  * Node Name: `http://127.0.0.1:8000/CHANGELOG.txt`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/CVS/root
  * Node Name: `http://127.0.0.1:8000/CVS/root`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/DEADJOE
  * Node Name: `http://127.0.0.1:8000/DEADJOE`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/FileZilla.xml
  * Node Name: `http://127.0.0.1:8000/FileZilla.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/WEB-INF/applicationContext.xml
  * Node Name: `http://127.0.0.1:8000/WEB-INF/applicationContext.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/WEB-INF/web.xml
  * Node Name: `http://127.0.0.1:8000/WEB-INF/web.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/WS_FTP.INI
  * Node Name: `http://127.0.0.1:8000/WS_FTP.INI`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/WS_FTP.ini
  * Node Name: `http://127.0.0.1:8000/WS_FTP.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/WinSCP.ini
  * Node Name: `http://127.0.0.1:8000/WinSCP.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/_framework/blazor.boot.json
  * Node Name: `http://127.0.0.1:8000/_framework/blazor.boot.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/_wpeprivate/config.json
  * Node Name: `http://127.0.0.1:8000/_wpeprivate/config.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/actuator/health
  * Node Name: `http://127.0.0.1:8000/actuator/health`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/adminer.php
  * Node Name: `http://127.0.0.1:8000/adminer.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/api-docs
  * Node Name: `http://127.0.0.1:8000/api-docs ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/app/etc/local.xml
  * Node Name: `http://127.0.0.1:8000/app/etc/local.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/code
  * Node Name: `http://127.0.0.1:8000/code`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/code%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `http://127.0.0.1:8000/code (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/code%3Fname=abc
  * Node Name: `http://127.0.0.1:8000/code (name)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/code/
  * Node Name: `http://127.0.0.1:8000/code/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/composer.json
  * Node Name: `http://127.0.0.1:8000/composer.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/composer.lock
  * Node Name: `http://127.0.0.1:8000/composer.lock`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/config/database.yml
  * Node Name: `http://127.0.0.1:8000/config/database.yml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/config/databases.yml
  * Node Name: `http://127.0.0.1:8000/config/databases.yml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/core
  * Node Name: `http://127.0.0.1:8000/core`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/elmah.axd
  * Node Name: `http://127.0.0.1:8000/elmah.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/filezilla.xml
  * Node Name: `http://127.0.0.1:8000/filezilla.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/i.php
  * Node Name: `http://127.0.0.1:8000/i.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/id_dsa
  * Node Name: `http://127.0.0.1:8000/id_dsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/id_rsa
  * Node Name: `http://127.0.0.1:8000/id_rsa`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/info.php
  * Node Name: `http://127.0.0.1:8000/info.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/key.pem
  * Node Name: `http://127.0.0.1:8000/key.pem`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/lfm.php
  * Node Name: `http://127.0.0.1:8000/lfm.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/myserver.key
  * Node Name: `http://127.0.0.1:8000/myserver.key`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/openapi.yaml
  * Node Name: `http://127.0.0.1:8000/openapi.yaml ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/phpinfo.php
  * Node Name: `http://127.0.0.1:8000/phpinfo.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/privatekey.key
  * Node Name: `http://127.0.0.1:8000/privatekey.key`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/server-info
  * Node Name: `http://127.0.0.1:8000/server-info`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/server-status
  * Node Name: `http://127.0.0.1:8000/server-status`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/server.key
  * Node Name: `http://127.0.0.1:8000/server.key`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/sftp-config.json
  * Node Name: `http://127.0.0.1:8000/sftp-config.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten
  * Node Name: `http://127.0.0.1:8000/shorten`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `http://127.0.0.1:8000/shorten (class.module.classLoader.DefaultAssertio...)({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten%3Fname=abc
  * Node Name: `http://127.0.0.1:8000/shorten (name)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/sitemanager.xml
  * Node Name: `http://127.0.0.1:8000/sitemanager.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/sites/default/files/.ht.sqlite
  * Node Name: `http://127.0.0.1:8000/sites/default/files/.ht.sqlite`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/sites/default/private/files/backup_migrate/scheduled/test.txt
  * Node Name: `http://127.0.0.1:8000/sites/default/private/files/backup_migrate/scheduled/test.txt`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats
  * Node Name: `http://127.0.0.1:8000/stats`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `http://127.0.0.1:8000/stats (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats%3Fname=abc
  * Node Name: `http://127.0.0.1:8000/stats (name)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/
  * Node Name: `http://127.0.0.1:8000/stats/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/.env
  * Node Name: `http://127.0.0.1:8000/stats/.env`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/.htaccess
  * Node Name: `http://127.0.0.1:8000/stats/.htaccess`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/6845776454750864333
  * Node Name: `http://127.0.0.1:8000/stats/6845776454750864333`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code
  * Node Name: `http://127.0.0.1:8000/stats/code`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code%3Fclass.module.classLoader.DefaultAssertionStatus=nonsense
  * Node Name: `http://127.0.0.1:8000/stats/code (class.module.classLoader.DefaultAssertio...)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code%3Fname=abc
  * Node Name: `http://127.0.0.1:8000/stats/code (name)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code/
  * Node Name: `http://127.0.0.1:8000/stats/code/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/trace.axd
  * Node Name: `http://127.0.0.1:8000/stats/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/swagger
  * Node Name: `http://127.0.0.1:8000/swagger ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/swagger-ui/index.html
  * Node Name: `http://127.0.0.1:8000/swagger-ui/index.html ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/swagger.json
  * Node Name: `http://127.0.0.1:8000/swagger.json ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/swagger.yaml
  * Node Name: `http://127.0.0.1:8000/swagger.yaml ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/swagger/ui/index.html
  * Node Name: `http://127.0.0.1:8000/swagger/ui/index.html ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/test.php
  * Node Name: `http://127.0.0.1:8000/test.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/trace.axd
  * Node Name: `http://127.0.0.1:8000/trace.axd`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/v2/api-docs
  * Node Name: `http://127.0.0.1:8000/v2/api-docs ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/v3/api-docs
  * Node Name: `http://127.0.0.1:8000/v3/api-docs ()({url,alias,ttl_seconds})`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/vb_test.php
  * Node Name: `http://127.0.0.1:8000/vb_test.php`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/vim_settings.xml
  * Node Name: `http://127.0.0.1:8000/vim_settings.xml`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/winscp.ini
  * Node Name: `http://127.0.0.1:8000/winscp.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/ws_ftp.ini
  * Node Name: `http://127.0.0.1:8000/ws_ftp.ini`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/zap2597521871942173559
  * Node Name: `http://127.0.0.1:8000/zap2597521871942173559`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000
  * Node Name: `http://127.0.0.1:8000 ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/ (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/ (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/code
  * Node Name: `http://127.0.0.1:8000/code ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/code%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/code (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/code%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/code (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/computeMetadata/v1/
  * Node Name: `http://127.0.0.1:8000/computeMetadata/v1/ ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/health
  * Node Name: `http://127.0.0.1:8000/health ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/health%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/health (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/health%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/health (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/latest/meta-data/
  * Node Name: `http://127.0.0.1:8000/latest/meta-data/ ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/metadata/instance
  * Node Name: `http://127.0.0.1:8000/metadata/instance ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/metadata/v1
  * Node Name: `http://127.0.0.1:8000/metadata/v1 ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/metrics
  * Node Name: `http://127.0.0.1:8000/metrics ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/metrics%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/metrics (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/metrics%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/metrics (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/opc/v1/instance/
  * Node Name: `http://127.0.0.1:8000/opc/v1/instance/ ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/opc/v2/instance/
  * Node Name: `http://127.0.0.1:8000/opc/v2/instance/ ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/openapi.json
  * Node Name: `http://127.0.0.1:8000/openapi.json ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/openapi.json%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/openapi.json (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/openapi.json%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/openapi.json (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/openstack/latest/meta_data.json
  * Node Name: `http://127.0.0.1:8000/openstack/latest/meta_data.json ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://127.0.0.1:8000/ready
  * Node Name: `http://127.0.0.1:8000/ready ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/ready%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/ready (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/ready%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/ready (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten
  * Node Name: `http://127.0.0.1:8000/shorten ()(------57c39933-173b-444e-92b2-50b9e72a5514
Content-Disposition: form-data; name="1"

{}
------57c39933-173b-444e-92b2-50b9e72a5514
Content-Disposition: form-data; name="0"

["$1:a:a"]
------57c39933-173b-444e-92b2-50b9e72a5514--
)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten
  * Node Name: `http://127.0.0.1:8000/shorten ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten
  * Node Name: `http://127.0.0.1:8000/shorten ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/shorten (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/shorten (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten/
  * Node Name: `http://127.0.0.1:8000/shorten/ ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats
  * Node Name: `http://127.0.0.1:8000/stats ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/stats (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/stats (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code
  * Node Name: `http://127.0.0.1:8000/stats/code ()(class.module.classLoader.DefaultAssertio...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/stats/code (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('cmd.exe /C echo s0gc0sqnjaau...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code%3F-d+allow_url_include%253d1+-d+auto_prepend_file%253dphp://input
  * Node Name: `http://127.0.0.1:8000/stats/code (-d allow_url_include=1 -d auto_prepend_f...)(<?php exec('echo s0gc0sqnjaau6qwlxgrn',$...)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``


Instances: 129

### Solution



### Reference



#### CWE Id: [ 388 ](https://cwe.mitre.org/data/definitions/388.html)


#### WASC Id: 20

#### Source ID: 4

### [ Non-Storable Content ](https://www.zaproxy.org/docs/alerts/10049/)



##### Informational (Medium)

### Description

The response contents are not storable by caching components such as proxy servers. If the response does not contain sensitive, personal or user-specific information, it may benefit from being stored and cached, to improve performance.

* URL: http://127.0.0.1:8000/health
  * Node Name: `http://127.0.0.1:8000/health`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: http://127.0.0.1:8000/openapi.json
  * Node Name: `http://127.0.0.1:8000/openapi.json`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: http://127.0.0.1:8000/ready
  * Node Name: `http://127.0.0.1:8000/ready`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: http://127.0.0.1:8000/stats/code
  * Node Name: `http://127.0.0.1:8000/stats/code`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: http://127.0.0.1:8000/shorten
  * Node Name: `http://127.0.0.1:8000/shorten ()({url,alias,ttl_seconds})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``

Instances: Systemic


### Solution

The content may be marked as storable by ensuring that the following conditions are satisfied:
The request method must be understood by the cache and defined as being cacheable ("GET", "HEAD", and "POST" are currently defined as cacheable)
The response status code must be understood by the cache (one of the 1XX, 2XX, 3XX, 4XX, or 5XX response classes are generally understood)
The "no-store" cache directive must not appear in the request or response header fields
For caching by "shared" caches such as "proxy" caches, the "private" response directive must not appear in the response
For caching by "shared" caches such as "proxy" caches, the "Authorization" header field must not appear in the request, unless the response explicitly allows it (using one of the "must-revalidate", "public", or "s-maxage" Cache-Control response directives)
In addition to the conditions above, at least one of the following conditions must also be satisfied by the response:
It must contain an "Expires" header field
It must contain a "max-age" response directive
For "shared" caches such as "proxy" caches, it must contain a "s-maxage" response directive
It must contain a "Cache Control Extension" that allows it to be cached
It must have a status code that is defined as cacheable by default (200, 203, 204, 206, 300, 301, 404, 405, 410, 414, 501).

### Reference


* [ https://datatracker.ietf.org/doc/html/rfc7234 ](https://datatracker.ietf.org/doc/html/rfc7234)
* [ https://datatracker.ietf.org/doc/html/rfc7231 ](https://datatracker.ietf.org/doc/html/rfc7231)
* [ https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html ](https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html)


#### CWE Id: [ 524 ](https://cwe.mitre.org/data/definitions/524.html)


#### WASC Id: 13

#### Source ID: 3

### [ User Agent Fuzzer ](https://www.zaproxy.org/docs/alerts/10104/)



##### Informational (Medium)

### Description

Check for differences in response based on fuzzed User Agent (eg. mobile sites, access as a Search Engine Crawler). Compares the response statuscode and the hashcode of the response body with the original response.

* URL: http://127.0.0.1:8000/metrics
  * Node Name: `http://127.0.0.1:8000/metrics`
  * Method: `GET`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 6.0; Windows NT 5.1)`
  * Evidence: ``
  * Other Info: ``
* URL: http://127.0.0.1:8000/metrics
  * Node Name: `http://127.0.0.1:8000/metrics`
  * Method: `GET`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 6.0)`
  * Evidence: ``
  * Other Info: ``
* URL: http://127.0.0.1:8000/metrics
  * Node Name: `http://127.0.0.1:8000/metrics`
  * Method: `GET`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/4.0 (compatible; MSIE 8.0; Windows NT 6.1)`
  * Evidence: ``
  * Other Info: ``
* URL: http://127.0.0.1:8000/metrics
  * Node Name: `http://127.0.0.1:8000/metrics`
  * Method: `GET`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/5.0 (Windows NT 10.0; Trident/7.0; rv:11.0) like Gecko`
  * Evidence: ``
  * Other Info: ``
* URL: http://127.0.0.1:8000/metrics
  * Node Name: `http://127.0.0.1:8000/metrics`
  * Method: `GET`
  * Parameter: `Header User-Agent`
  * Attack: `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/75.0.3739.0 Safari/537.36 Edg/75.0.109.0`
  * Evidence: ``
  * Other Info: ``

Instances: Systemic


### Solution



### Reference


* [ https://owasp.org/projects/web-security-testing-guide ](https://owasp.org/projects/web-security-testing-guide)



#### Source ID: 1


