## ONVIF

### I am using below combination.
* onvif-zeep
* Python version is 3.11.9
* pyenv virtualenv
python-onvif, onvif-python and python-onvif-zeep didn't work on my environment.

```bash
$ pip install onvif-zeep
$ which python
/home/ichiri/.pyenv/versions/3.11.9/envs/onvif_stable/bin/python
```

You need to enable ONVIF and create user and password for ONVIF on NRV Web Configuration/Network/Advanced/Integration Protocol.

## ISAPI

ISAPI is RESTful.  So you don't need any specific library but just requests to handle RESTful GET and POST.
To access ISAPI, use the same username and password as when you access NVR or camera web configuration page.
When I specified port number 80, NVR returned error. 
When I omit port number, NVR returned response 200 properly.