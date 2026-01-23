# python-dev


@@ Branches @@
  * base
    - Working version of application
    - Only merges with dev, debug and testing branch
    - No folder/file creation or modifications
      
  * dev
    -No creation/modification
    -All features must branch from here
    -Merge with features and base only
    
  * feature-structure
    -Initial document structure, feature independant
      docs
        |features
        |changelog.md
        |README.md
      public
      private
      lib
  
  * feature-rewrite
    -Create the htaccess file to Redirect all traffic to endpoint
    -Create public/index.py endpoint
    -Print out the "Content-Type: text/html\n\n"<!DOCTYPE html><html><head></head><body>endpoint</body></html>
    
  * feature-http

  * feature-routing

  * feature-routing-mw
