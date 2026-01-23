#!/usr/bin/python

from base.di.container import Container
from app.App import App
from app.config.constants import strConfigPath

objApp = App(strConfigPath)