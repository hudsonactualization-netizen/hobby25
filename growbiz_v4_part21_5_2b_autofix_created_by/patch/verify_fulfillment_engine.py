import fulfillment_engine, inspect
print("Loaded from:", fulfillment_engine.__file__)
src = inspect.getsource(fulfillment_engine.queue_publish_job)
print(src)
