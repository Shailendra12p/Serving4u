
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.db.models import Sum
from django.conf import settings
import razorpay
from .models import login_table
from .models import detail_table
from .models import event_table
from .models import volunteer_applications
from .models import donate_clothes
from .models import donate_books
from .models import donate_food
from .models import donate_money

# Helper to safely retrieve authenticated user context
def get_user_session_context(request):
    ngo = False
    profiledata = None
    user = None
    try:
        uid = request.session.get('log_id')
        if uid:
            user = login_table.objects.get(id=uid)
            if user.role == "NGO":
                ngo = True
            try:
                profiledata = detail_table.objects.get(login_id=uid)
            except detail_table.DoesNotExist:
                profiledata = None
    except Exception as e:
        pass
    return {'ngo': ngo, 'profiledata': profiledata, 'user': user}

def index(request):
    session_ctx = get_user_session_context(request)
    allevents = event_table.objects.all().order_by('-id')
    context = {
        'ngo': session_ctx['ngo'],
        'profiledata': session_ctx['profiledata'],
        'user': session_ctx['user'],
        'allevents': allevents,
    }
    return render(request, 'index.html', context)

def basic(request):
    return render(request, 'basic.html')

def about(request):
    session_ctx = get_user_session_context(request)
    context = {
        'ngo': session_ctx['ngo'],
        'profiledata': session_ctx['profiledata'],
        'user': session_ctx['user'],
    }
    return render(request, 'about.html', context)

def contact(request):
    session_ctx = get_user_session_context(request)
    context = {
        'ngo': session_ctx['ngo'],
        'profiledata': session_ctx['profiledata'],
        'user': session_ctx['user'],
    }
    return render(request, 'contact.html', context)


def submitcontact(request):
    if request.method == 'POST':
        message = request.POST.get("message")
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")


        from .models import Contact
        savecontact = Contact(message=message,name=name,email=email,subject=subject)
        savecontact.save()
        messages.success(request, 'Response Recorded')
        return redirect(index)
    else:
        messages.error(request, 'error occured')


def login(request):
    return render(request, 'login.html')

def signup(request):
    return render(request, 'signup.html')

def viewdata(request):
    if request.method == 'POST':
        email = request.POST.get("email")
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        role = request.POST.get("usertype")


        logindata = login_table(email=email, name=name, phone_no=phone, password=password,
                                role=role, status="0")
        logindata.save()

        if role == "NGO":
            messages.info(request, 'Registration Done Successfully. Please wait for your profile Approval. It will take around 2-3 days.')
        else:
            messages.success(request, 'Data Inserted Successfully. you can login now')
        return redirect(index)
    else:
        messages.error(request, 'error occured')

    return redirect(index)

def checklogin(request):
    if request.method == 'POST':
        username = request.POST['email']
        password = request.POST['password']

        try:
            user = login_table.objects.get(email=username, password=password)


        except login_table.DoesNotExist:
            user = None

        if user is not None:
            if user.role == "NGO" and user.status == "0":
                print(user.role)
                print(user.status)
                messages.error(request, 'Your Profile is Under Approval Process. This may take upto 3 working days.')
            else:
                request.session['log_user'] = user.email
                request.session['log_id'] = user.id
                request.session.save()
                print("successfully logged in")
                messages.success(request, 'Successfully Logged In')
                return redirect(index)
        else:
            print("not logged in")
            messages.error(request, 'Invalid USER ID')
    return redirect(login)

def logout(request):
    try:
        del request.session['log_user']
        del request.session['log_id']
    except:
        pass
    return redirect(index)

def completeprofile(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'profiledata': profiledata,
        }
        return render(request, 'completeprofile.html', context)

    except:
        pass
    return render(request, 'completeprofile.html')

def completeprofilesubmit(request):
    uid = request.session['log_id']
    if request.method == 'POST':
        nwebsite = request.POST.get("website")
        ngophone = request.POST.get("ngophone")
        file = request.FILES['dp']
        naddress = request.POST.get("address")
        ndescription = request.POST.get("description")


        userdata = detail_table(login_id=login_table(id=uid), website=nwebsite,display_pic=file, ngo_helpline=ngophone, ngo_desc=ndescription, address=naddress)
        userdata.save()
        messages.success(request, 'Data Inserted Successfully.')
        return redirect(index)
    else:
        messages.error(request, 'error occured')


def ngoprofile(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
        }
        return render(request, 'ngoprofile.html', context)

    except:
        pass
    return render(request, 'ngoprofile.html')

def editprofilengo(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
        }
        return render(request, 'editprofilengo.html', context)

    except:
        pass
    return render(request, 'editprofilengo.html')

def datasave(request):
    uid = request.session['log_id']
    if request.method == 'POST':
      name = request.POST.get("name")
      phone = request.POST.get("phone")
      website = request.POST.get("website")
      ngophone = request.POST.get("ngophone")
      address = request.POST.get("address")
      description = request.POST.get("description")


      cuser = detail_table.objects.get(login_id=uid)

      cuser.website = website
      cuser.ngo_helpline = ngophone
      cuser.ngo_desc = description
      cuser.address = address

      cuser.save(update_fields=['website', 'ngo_helpline', 'ngo_desc', 'address'])

      cuser1 = login_table.objects.get(id=uid)

      cuser1.name = name
      cuser1.phone_no = phone

      cuser1.save(update_fields=['name', 'phone_no'])

      messages.success(request, 'Data Updated Successfully. ')

      return redirect(editprofilengo)

    else:
      messages.error(request, 'error occured')


    return redirect(editprofilengo)

def changepw(request):
    uid = request.session['log_id']
    if request.method == 'POST':
      cpw = request.POST.get("oldpassword")
      npw = request.POST.get("password")

      cusercheck = login_table.objects.get(id=uid)

      checkpw = cusercheck.password
      print(checkpw)
      print(cpw)

      if checkpw == cpw:
          cuser1 = login_table.objects.get(id=uid)
          cuser1.password = npw
          cuser1.save(update_fields=['password'])
          messages.success(request, 'Password Changed Successfully. ')
      else:
          messages.error(request, 'Current Password is wrong.')

    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def changedp(request):
    uid = request.session['log_id']
    if request.method == 'POST':
      file = request.FILES['changedp']



      cuser1 = detail_table.objects.get(login_id=uid)
      cuser1.display_pic = file
      cuser1.save(update_fields=['display_pic'])
      messages.success(request, 'Picture Changed Successfully. ')

    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def profile(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
        }
        return render(request, 'profile.html', context)

    except:
        pass
    return render(request, 'profile.html')

def editprofile(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
        }
        return render(request, 'editprofile.html', context)

    except:
        pass
    return render(request, 'editprofile.html')

def datasaveuser(request):
    uid = request.session['log_id']
    if request.method == 'POST':
      name = request.POST.get("name")
      phone = request.POST.get("phone")


      cuser1 = login_table.objects.get(id=uid)

      cuser1.name = name
      cuser1.phone_no = phone

      cuser1.save(update_fields=['name', 'phone_no'])

      messages.success(request, 'Data Updated Successfully. ')

      return redirect(editprofile)

    else:
      messages.error(request, 'error occured')


    return redirect(editprofile)


def addevent(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
        }
        return render(request, 'addevent.html', context)

    except:
        pass
    return render(request, 'addevent.html')

def addeventsubmit(request):
    uid = request.session['log_id']
    if request.method == 'POST':
        name = request.POST.get("name")
        date = request.POST.get("date")
        time = request.POST.get("time")
        file = request.FILES['dp']
        location = request.POST.get("location")
        volunteer = request.POST.get("volunteer")
        description = request.POST.get("description")


        eventdata = event_table(event_name=name, event_desc=description,event_pic=file, ngo_id=login_table(id=uid), volunteer=volunteer, event_location=location, event_date=date, event_time=time)
        eventdata.save()
        messages.success(request, 'Data Inserted Successfully.')
        return redirect(addevent)
    else:
        messages.error(request, 'error occured')

def manageevent(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myevents = event_table.objects.filter(ngo_id=uid)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'myevents': myevents,
        }
        return render(request, 'myevents.html', context)

    except:
        pass
    return render(request, 'myevents.html')


def deleteevent(request, deid):
    uid = request.session['log_id']


    event_table.objects.get(id=deid).delete()
    messages.error(request, 'Event Deleted')

    return redirect(manageevent)

def reqcan(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myevents = event_table.objects.filter(ngo_id=uid)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'myevents': myevents,
        }
        return render(request, 'reqcan.html', context)

    except:
        pass
    return render(request, 'reqcan.html')

def reqcansubmit(request):
    uid = request.session['log_id']
    if request.method == 'POST':
      canno = request.POST.get("canno")
      eventid = request.POST.get("eventname")


      selevent = event_table.objects.get(id=eventid)


      selevent.volunteer = canno

      selevent.save(update_fields=['volunteer'])

      messages.success(request, 'Data Inserted Successfully. ')

      return redirect(reqcan)

    else:
      messages.error(request, 'error occured')


    return redirect(reqcan)

def allngo(request):
    session_ctx = get_user_session_context(request)
    filterngouser = login_table.objects.filter(role="NGO", status="1").values('id')
    try:
        allngodata = detail_table.objects.filter(login_id__in=filterngouser)
    except detail_table.DoesNotExist:
        allngodata = None

    context = {
        'ngo': session_ctx['ngo'],
        'user': session_ctx['user'],
        'profiledata': session_ctx['profiledata'],
        'allngodata': allngodata,
    }
    return render(request, 'program.html', context)


def viewevents(request, veid):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myevents = event_table.objects.filter(ngo_id=veid)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'myevents': myevents,
        }
        return render(request, 'viewevents.html', context)

    except:
        myevents = event_table.objects.filter(ngo_id=veid)

        context = {
            'myevents': myevents,
        }
        return render(request, 'viewevents.html', context)


def viewngo(request, vnid):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        ngodetail = detail_table.objects.get(id=vnid)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'ngodetail': ngodetail,
        }
        return render(request, 'viewngo.html', context)

    except:
        ngodetail = detail_table.objects.get(id=vnid)

        context = {
            'ngodetail': ngodetail,
        }
        return render(request, 'viewngo.html', context)

def events(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        allevents = event_table.objects.all()

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'allevents': allevents,
        }
        return render(request, 'events.html', context)
    except:
        allevents = event_table.objects.all()

        context = {

            'allevents': allevents,
        }
        return render(request, 'events.html', context)

def eventsingle(request, esid):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        eventdetail = event_table.objects.get(id=esid)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'eventdetail': eventdetail,
        }
        return render(request, 'eventsingle.html', context)

    except:
        eventdetail = event_table.objects.get(id=esid)

        context = {
            'eventdetail': eventdetail,
        }
        return render(request, 'eventsingle.html', context)


def ngodet(request, ndid):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        ngodetail = detail_table.objects.get(login_id=login_table(id=ndid))

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'ngodetail': ngodetail,
        }
        return render(request, 'viewngo.html', context)
    except:
        ngodetail = detail_table.objects.get(login_id=login_table(id=ndid))

        context = {
            'ngodetail': ngodetail,
        }
        return render(request, 'viewngo.html', context)

def beavol(request, bavid):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        try:
            volaps = volunteer_applications.objects.get(l_id=uid, event_id=bavid)
        except volunteer_applications.DoesNotExist:
            volaps = None

        if volaps is None:
            voldata = volunteer_applications(l_id=login_table(id=uid), event_id=event_table(id=bavid), status="0")
            voldata.save()

            messages.success(request, 'Applied for Volunteer. Please wait for approval.')

            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
        else:
            messages.error(request, 'You Have already applied for this.')
            return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

    except:
        messages.error(request, 'Please Login.')
        return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def applyvolunteer(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        eventsdata = event_table.objects.all()

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'eventsdata': eventsdata,
        }
        return render(request, 'applyvolunteer.html', context)
    except:
        pass
        return render(request, 'applyvolunteer.html')

def applyforvol(request):
    try:
        uid = request.session['log_id']
        if request.method == 'POST':
          eventid = request.POST.get("eventid")

          try:
              volaps = volunteer_applications.objects.get(l_id=uid,event_id=eventid)
          except volunteer_applications.DoesNotExist:
              volaps = None

          if volaps is None:
              voldata = volunteer_applications(l_id=login_table(id=uid), event_id=event_table(id=eventid), status="0")
              voldata.save()

              messages.success(request, 'Applied for Volunteer. Please wait for approval.')

              return HttpResponseRedirect(request.META.get('HTTP_REFERER'))
          else:
              messages.error(request, 'You Have already applied for this.')
              return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

    except:
        messages.error(request, 'Please Login.')
    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))


def viewcan(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        mylogindata = event_table.objects.filter(ngo_id=login_table(id=uid)).values('id')

        try:
            appliedcandata = volunteer_applications.objects.filter(event_id__in=mylogindata)
        except volunteer_applications.DoesNotExist:
            appliedcandata = None



        print(appliedcandata)


        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'appliedcandata': appliedcandata,
        }
        return render(request, 'viewcan.html', context)
    except:
        pass
        return render(request, 'viewcan.html')

def acceptcan(request, acid):
    uid = request.session['log_id']

    upvolstat = volunteer_applications.objects.get(id=acid)

    volcount = upvolstat.event_id.volunteer
    eventid = upvolstat.event_id.id

    selevent = event_table.objects.get(id=eventid)

    if volcount > 0:
        upvolstat.status = "1"
        upvolstat.show_interest_button = False

        upvolstat.save(update_fields=['status','show_interest_button'])
        volcount -= 1

        selevent.volunteer = volcount
        selevent.save(update_fields=['volunteer'])

        messages.success(request, 'Candidate Approved. ')
    else:
        messages.error(request, 'Required number of volunteers are selected already. ')

    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def rejectcan(request, rcid):
    uid = request.session['log_id']

    upvolstat = volunteer_applications.objects.get(id=rcid)


    upvolstat.status = "2"
    upvolstat.rejected = True

    upvolstat.save(update_fields=['status','rejected'])

    messages.error(request, 'Candidate Rejected. ')

    return HttpResponseRedirect(request.META.get('HTTP_REFERER'))

def viewmyapplications(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myappdata = volunteer_applications.objects.filter(l_id=uid)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'myappdata': myappdata,
        }
        return render(request, 'viewmyapplications.html', context)
    except:
        pass
        return render(request, 'viewmyapplications.html')

def donateclothes(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        fetchngo = detail_table.objects.all()

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'fetchngo': fetchngo,
        }
        return render(request, 'donateclothes.html', context)
    except:
        pass
        return render(request, 'donateclothes.html')

def donateclothessubmit(request):
    uid = request.session['log_id']
    if request.method == 'POST':
        agegroup = request.POST.get("agegroup")
        pairs = request.POST.get("pairs")
        gender = request.POST.get("gender")
        ngoid = request.POST.get("ngoid")


        donatedata = donate_clothes(l_id=login_table(id=uid),ngo_id=detail_table(id=ngoid), age_group=agegroup, suitable_gender=gender, pairs=pairs)
        donatedata.save()


        messages.success(request, 'Donation Done Successfully.')
        return redirect(donateclothes)
    
def donatebooks(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        fetchngo = detail_table.objects.all()

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'fetchngo': fetchngo,
        }
        return render(request, 'donatebooks.html', context)
    except:
        pass
        return render(request, 'donatebooks.html')


def donatebooksubmit(request):
    uid = request.session['log_id']
    if request.method == 'POST':
        bookname = request.POST.get("bookname")
        quan = request.POST.get("quan")
        bookdesc = request.POST.get("bookdesc")
        ngoid = request.POST.get("ngoid")

        donatedata = donate_books(l_id=login_table(id=uid), ngo_id=detail_table(id=ngoid), book_name=bookname,
                                    book_desc=bookdesc, book_quantity=quan)
        donatedata.save()

        messages.success(request, 'Donation Done Successfully.')
        return redirect(donatebooks)

def donatefood(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        fetchngo = detail_table.objects.all()

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'fetchngo': fetchngo,
        }
        return render(request, 'donatefood.html', context)
    except:
        pass
        return render(request, 'donatefood.html')

def donatefoodsubmit(request):
    uid = request.session['log_id']
    if request.method == 'POST':
        foodname = request.POST.get("foodname")
        foodweight = request.POST.get("foodweight")
        makingdatetime = request.POST.get("makingdatetime")
        expdatetime = request.POST.get("expdatetime")
        donationdate = request.POST.get("donationdate")
        ngoid = request.POST.get("ngoid")
        file = request.FILES['foodsample']

        donatedata = donate_food(l_id=login_table(id=uid), ngo_id=detail_table(id=ngoid), food_name=foodname,
                                    food_kg=foodweight, making_datetime=makingdatetime, expiry_datetime=expdatetime, donation_date=donationdate, samplefood_pic=file)
        donatedata.save()

        messages.success(request, 'Donation Done Successfully.')
        return redirect(donatefood)

def donatemoney(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        fetchngo = detail_table.objects.all()

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'fetchngo': fetchngo,
        }
        return render(request, 'donatemoney.html', context)
    except:
        pass
        return render(request, 'donatemoney.html')

def donatemoneysubmit(request):
    uid = request.session['log_id']
    if request.method == 'POST':
        paytype = request.POST.get("paymentMethod")
        damount = request.POST.get("amount")
        ngoid = request.POST.get("ngoid") 
        if paytype == "card":
            cname = request.POST.get("name")
            cnumber = request.POST.get("number")
            cvv = request.POST.get("security-code")
            exp = request.POST.get("expiration-month-and-year")
            print(paytype)

            if cnumber == '4242424242424242' and cvv == '123' and exp == '01/25':
                print("payment accepted")

                donatedata = donate_money(l_id=login_table(id=uid), ngo_id=detail_table(id=ngoid), amount=damount)
                donatedata.save()

                messages.success(request, 'Donation Done Successfully.')
                return redirect(donatemoney)
            else:
                messages.error(request, 'Payment Failed.')
                return redirect(donatemoney)
        elif paytype == "online":
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_SECRET_KEY))
            total_amount = int(float(damount) * 100)  # Razorpay needs amount in paise
            razorpay_order = client.order.create({
                "amount": total_amount,
                "currency": "INR",
                "receipt": f"order_rcptid_{uid}",
                "payment_capture": "1",
            })
            donatedata = donate_money(l_id=login_table(id=uid), ngo_id=detail_table(id=ngoid), amount=damount)
            donatedata.save()
            return render(request, "payment.html", {
                "razorpay_order_id": razorpay_order['id'],
                "amount": total_amount,
                "key": settings.RAZORPAY_KEY_ID,
                "currency": "INR",
            })

def receivedmoney(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myngo = detail_table.objects.get(login_id=uid)

        print(myngo)

        ngomoney = donate_money.objects.filter(ngo_id=myngo)
        print(ngomoney)


        totaldonation = donate_money.objects.filter(ngo_id=myngo).aggregate(Sum('amount'))
        print(totaldonation)

        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'ngomoney': ngomoney,
            'totaldonation': totaldonation,
        }
        return render(request, 'receivedmoney.html', context)
    except:
        pass
        return render(request, 'receivedmoney.html')

def receivedfood(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myngo = detail_table.objects.get(login_id=uid)

        print(myngo)

        ngofood = donate_food.objects.filter(ngo_id=myngo)
        print(ngofood)




        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'ngofood': ngofood,
        }
        return render(request, 'receivedfood.html', context)
    except:
        pass
        return render(request, 'receivedfood.html')

def receivedclothes(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myngo = detail_table.objects.get(login_id=uid)

        print(myngo)

        ngoclothes = donate_clothes.objects.filter(ngo_id=myngo)
        print(ngoclothes)




        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'ngoclothes': ngoclothes,
        }
        return render(request, 'receivedclothes.html', context)
    except:
        pass
        return render(request, 'receivedclothes.html')

def receivedbooks(request):
    try:
        uid = request.session['log_id']
        user = login_table.objects.get(id=uid)
        ngo = False
        if user.role == "NGO":
            ngo = True
            print(ngo)
            print(user.role)

        myngo = detail_table.objects.get(login_id=uid)

        print(myngo)

        ngobooks = donate_books.objects.filter(ngo_id=myngo)
        print(ngobooks)




        try:
            profiledata = detail_table.objects.get(login_id=uid)
        except detail_table.DoesNotExist:
            profiledata = None

        context = {
            'ngo': ngo,
            'user': user,
            'profiledata': profiledata,
            'ngobooks': ngobooks,
        }
        return render(request, 'receivedbooks.html', context)
    except:
        pass
        return render(request, 'receivedbooks.html')